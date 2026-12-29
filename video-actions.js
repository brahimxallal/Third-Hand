// Shared by the player and the filming phone. The PC validates the exact export and the elapsed time.
// Only the page that received the tap can finish the countdown. Either phone can withdraw it.
function VideoActions(panel, trash, close, send, onError) {
  'use strict';
  function icon(path) {
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + path + '"/></svg>';
  }
  trash.innerHTML = icon('M4 6h16M9 6V3h6v3M6 7l1 12q0 2 2 2h6q2 0 2-2l1-12M10 10v7m4-7v7');
  close.innerHTML = icon('M6 6l12 12M6 18L18 6');
  panel.innerHTML = '<div class="deletion-clock" aria-hidden="true"><svg viewBox="0 0 36 36">' +
    '<circle cx="18" cy="18" r="15.5" opacity=".2"/><circle cx="18" cy="18" r="15.5" pathLength="100" class="deletion-fill"/></svg><b>4</b></div>' +
    '<div role="status"><strong>Deleting permanently</strong><small>Finished video only</small></div>' +
    '<button type="button" aria-label="Undo video deletion">' + icon('M9 4l-6 6 6 6M3 10h11a6 6 0 0 1 6 6v3') + 'Undo</button>';
  var undo = panel.querySelector('button'), fill = panel.querySelector('.deletion-fill'), number = panel.querySelector('b');
  var active = null, mine = '', sending = false, frame = 0, until = 0, last = '', expired = '';
  function request(step, item) {
    return send({type:'videoRemoval', step:step, key:item.key, revision:item.revision, operation:item.operation});
  }
  function withdraw() {
    if (!active || undo.disabled) return;
    mine = '';
    undo.disabled = true;
    request('undo', active).then(function(ok) {
      if (!ok && active) { undo.disabled = false; onError('Could not confirm Undo. Check the PC.'); }
    });
  }
  undo.onclick = withdraw;
  document.addEventListener('visibilitychange', function() {
    if (document.hidden && mine) { mine = ''; withdraw(); }
  });
  function draw() {
    if (!active) return;
    var ms = Math.max(0, until - performance.now());
    var next = String(Math.ceil(ms / 1000));
    if (number.textContent !== next) number.textContent = next;
    fill.style.strokeDashoffset = ms / 40;
    if (ms > 0) { frame = requestAnimationFrame(draw); return; }
    if (mine === active.operation && !document.hidden) {
      mine = '';
      undo.disabled = true;
      request('finish', active).then(function(ok) {
        if (!ok && active) onError('Check the video on the PC. Deletion was not confirmed.');
      });
    }
  }
  function start(video) {
    if (sending || active || !video || !video.export || video.export.pending || document.hidden) return;
    var bytes = crypto.getRandomValues(new Uint8Array(12));
    mine = Array.from(bytes, function(n) { return ('0' + n.toString(16)).slice(-2); }).join('');
    sending = true;
    request('start', {key:video.key, revision:video.export.revision, operation:mine}).then(function(ok) {
      sending = false;
      if (!ok) { mine = ''; onError('Video unchanged. Try again when the PC is connected.'); }
    });
  }
  function update(video) {
    var info = video && video.export, pending = info && info.pending;
    if (!pending || expired === pending) {
      if (active) {
        cancelAnimationFrame(frame);
        if (active.operation === mine) mine = '';
        active = null;
      }
      panel.hidden = true;
      return false;
    }
    if (!active || pending !== active.operation) {
      cancelAnimationFrame(frame);
      active = {key:video.key, revision:info.revision, operation:pending};
      until = performance.now() + (mine === pending ? 4000 : Math.min(4000, info.ms));
      panel.hidden = false;
      undo.disabled = false;
      if (document.activeElement === trash) undo.focus({preventScroll:true});
      draw();
      last = pending;
      setTimeout(function() {
        if (last !== pending || !active) return;
        expired = pending;
        update(null);
        onError('Countdown expired. Check the video on the PC.');
      }, 8500);
    }
    return true;
  }
  return {start:start, update:update};
}
