//! The moves of a finished video on the processor, for a PC without a graphics card that can do them.
//!
//! One call makes one picture: the part of the film that shows, in the size of the video. The film's picture and the finished one are
//! yuv420p, one plane after the other, as FFmpeg writes and reads them. Every pixel is weighed with Lanczos over exactly the pixels
//! of the film that lie under it, so a slow move is as smooth as the film, and nothing is ever moved by whole pixels.
//!
//! No package is used, and nothing here allocates more than two rows for each thread.

use std::f32::consts::PI;

/// How far the weights of a pixel reach, in pixels of the finished picture. FFmpeg's own lanczos does the same.
const REACH: f32 = 3.0;

/// Which pixels of the film make one pixel of the video, and how much each of them counts.
struct Weights {
    first: Vec<usize>,
    many: usize,
    parts: Vec<f32>,
}

fn lanczos(x: f32) -> f32 {
    if x == 0.0 {
        return 1.0;
    }
    if x.abs() >= REACH {
        return 0.0;
    }
    let p = PI * x;
    REACH * p.sin() * (p / REACH).sin() / (p * p)
}

impl Weights {
    /// from: where the part that shows begins. long: how much of the film it has. Both in pixels of the film.
    fn new(film: usize, fit: usize, from: f32, long: f32) -> Self {
        let step = long / fit as f32;
        let wide = step.max(1.0); // A picture that gets bigger is only smoothed as far as its own pixels.
        let many = ((REACH * wide).ceil() as usize * 2 + 1).min(film);
        let (mut first, mut parts) = (Vec::with_capacity(fit), Vec::with_capacity(fit * many));
        for n in 0..fit {
            let middle = from + (n as f32 + 0.5) * step - 0.5;
            let begin = ((middle - REACH * wide).ceil().max(0.0) as usize).min(film - many);
            let at = parts.len();
            for one in begin..begin + many {
                parts.push(lanczos((one as f32 - middle) / wide));
            }
            let sum: f32 = parts[at..].iter().sum(); // Also at the border, where some of them are missing.
            parts[at..].iter_mut().for_each(|part| *part /= sum);
            first.push(begin);
        }
        Weights { first, many, parts }
    }

    fn of(&self, n: usize) -> (usize, &[f32]) {
        (self.first[n], &self.parts[n * self.many..(n + 1) * self.many])
    }
}

/// The rows of one plane that begin with `top`. First the rows of the film become one, then its pixels.
#[inline(always)]
fn rows(film: &[u8], wide: usize, across: &Weights, down: &Weights, top: usize, out: &mut [u8]) {
    let fit = across.first.len();
    let (low, high) = (across.first[0], across.first[fit - 1] + across.many);
    let mut line = vec![0f32; high - low];
    for (n, row) in out.chunks_exact_mut(fit).enumerate() {
        let (begin, parts) = down.of(top + n);
        line.fill(0.0);
        for (one, &part) in parts.iter().enumerate() {
            if part == 0.0 {
                continue;
            }
            let from = &film[(begin + one) * wide + low..(begin + one) * wide + high];
            for (sum, &light) in line.iter_mut().zip(from) {
                *sum += light as f32 * part;
            }
        }
        for (x, pixel) in row.iter_mut().enumerate() {
            let (begin, parts) = across.of(x);
            let from = &line[begin - low..begin - low + across.many];
            let mut eight = [0f32; 8];
            let (a, b) = (from.chunks_exact(8), parts.chunks_exact(8));
            let rest: f32 = a.remainder().iter().zip(b.remainder()).map(|(x, y)| x * y).sum();
            for (a, b) in a.zip(b) {
                for i in 0..8 {
                    eight[i] += a[i] * b[i];
                }
            }
            *pixel = (eight.iter().sum::<f32>() + rest + 0.5) as u8; // `as` stops at 0 and 255.
        }
    }
}

#[cfg(target_arch = "x86_64")]
#[target_feature(enable = "avx2,fma")]
unsafe fn rows_avx2(film: &[u8], wide: usize, across: &Weights, down: &Weights, top: usize, out: &mut [u8]) {
    rows(film, wide, across, down, top, out)
}

fn quickest(film: &[u8], wide: usize, across: &Weights, down: &Weights, top: usize, out: &mut [u8]) {
    #[cfg(target_arch = "x86_64")]
    if std::is_x86_feature_detected!("avx2") && std::is_x86_feature_detected!("fma") {
        return unsafe { rows_avx2(film, wide, across, down, top, out) };
    }
    rows(film, wide, across, down, top, out)
}

/// zoom: how much closer, 1 or more. aim: the point of the picture that stays where it is, each from 0 to 1.
pub fn picture(film: &[u8], size: (usize, usize), out: &mut [u8], fit: (usize, usize), zoom: f32, aim: (f32, f32), threads: usize) {
    let mut jobs = Vec::new();
    let (mut film, mut out) = (film, out);
    let halves = |(w, h): (usize, usize)| (w / 2, h / 2);
    let planes = [(size, fit), (halves(size), halves(fit)), (halves(size), halves(fit))];
    let weights: Vec<_> = planes[..2]
        .iter()
        .map(|&((wide, high), (w, h))| {
            let part = |all: usize, to: usize, at: f32| {
                let long = all as f32 / zoom;
                Weights::new(all, to, (all as f32 - long) * at, long)
            };
            (part(wide, w, aim.0), part(high, h, aim.1))
        })
        .collect();
    for (n, &((wide, high), (w, h))) in planes.iter().enumerate() {
        let (plane, more) = film.split_at(wide * high);
        let (into, left) = out.split_at_mut(w * h);
        (film, out) = (more, left);
        let each = h.div_ceil(threads.max(1));
        for (band, piece) in into.chunks_mut(each * w).enumerate() {
            jobs.push((plane, wide, &weights[n.min(1)], band * each, piece, band % threads.max(1)));
        }
    }
    std::thread::scope(|scope| {
        let mut hands: Vec<Vec<_>> = (0..threads.max(1)).map(|_| Vec::new()).collect();
        for job in jobs {
            let hand = job.5;
            hands[hand].push(job);
        }
        let mine = hands.remove(0);
        let work = |jobs: Vec<(&[u8], usize, &(Weights, Weights), usize, &mut [u8], usize)>| {
            for (plane, wide, (across, down), top, piece, _) in jobs {
                quickest(plane, wide, across, down, top, piece);
            }
        };
        for jobs in hands {
            scope.spawn(move || work(jobs));
        }
        work(mine);
    });
}

/// Which way of calling this library speaks.
#[no_mangle]
pub extern "C" fn thirdhand_move_version() -> u32 {
    1
}

/// Returns 1, or 0 if the numbers make no sense. Then nothing was written.
///
/// # Safety
/// `film` has wide * high * 3 / 2 bytes and `out` w * h * 3 / 2. Nobody else writes to them meanwhile.
#[no_mangle]
pub unsafe extern "C" fn thirdhand_move(
    film: *const u8, wide: u32, high: u32, out: *mut u8, w: u32, h: u32, zoom: f32, x: f32, y: f32, threads: u32,
) -> u32 {
    let sides = [wide, high, w, h];
    let good = !film.is_null() && !out.is_null() && sides.iter().all(|n| (16..=16384).contains(n) && n % 2 == 0)
        && (1.0..=16.0).contains(&zoom) && (0.0..=1.0).contains(&x) && (0.0..=1.0).contains(&y) && (1..=64).contains(&threads);
    if !good {
        return 0;
    }
    let (size, fit) = ((wide as usize, high as usize), (w as usize, h as usize));
    let film = std::slice::from_raw_parts(film, size.0 * size.1 * 3 / 2);
    let out = std::slice::from_raw_parts_mut(out, fit.0 * fit.1 * 3 / 2);
    picture(film, size, out, fit, zoom, (x, y), threads as usize);
    1
}
