// Finds the PC again after it has gone into another network, or this phone has. While the PC is there, its stream tells the page under
// which addresses it can be found. Once it is gone, the page asks at all of them, and goes where the same Third Hand answers.
var Ways = (function() {
  var told = null, gone = false, timer = 0, pause = 0;

  // Whether the same Third Hand is there. Nobody else can answer what it told this page about this address.
  function ask(way, ms) {
    var ctl = window.AbortController ? new AbortController() : null;
    var limit = setTimeout(function() { if (ctl) ctl.abort(); }, ms);
    return fetch(way.url + '/api/here?role=' + told.role + '&ask=' + told.ask,
      ctl ? {cache:'no-store', credentials:'omit', signal:ctl.signal} : {cache:'no-store', credentials:'omit'})
      .then(function(r) { return r.json(); }).then(function(said) { return said.answer === way.answer; })
      .catch(function() { return false; }).then(function(same) { clearTimeout(limit); return same; });
  }
  function look() {
    clearTimeout(timer);
    if (!gone || !told || document.hidden) return;
    var news = told, home = Promise.resolve(false);
    news.ways.forEach(function(way) { if (way.url === location.origin) home = ask(way, 1000); });
    news.ways.forEach(function(way) {
      if (way.url === location.origin) return;
      ask(way, 2500).then(function(same) {
        if (!same) return;
        // If the old address answers too, Third Hand has only started again, and the page connects by itself.
        home.then(function(here) { if (!here && gone && news === told) go(way); });
      });
    });
    pause = Math.min(5000, pause ? pause * 1.4 : 1500);
    timer = setTimeout(look, pause);
  }
  // A browser keeps the settings of a page for one address only, so they come along. No server sees what is behind the #.
  function go(way) {
    var keep = {};
    gone = false;
    try {
      Object.keys(localStorage).forEach(function(key) { if (/^(stagerig_|passage\/)/.test(key)) keep[key] = localStorage.getItem(key); });
    } catch (e) {}
    location.replace(way.url + '/move/' + told.role + '/' + told.ask + '/' + way.go + '#' +
      encodeURIComponent(JSON.stringify({to:location.pathname, keep:keep, open:ways.open()})));
  }

  var ways = {
    hear: function(news) { told = news; },
    lost: function() {
      if (gone) return;
      gone = true;
      pause = 0;
      look();
    },
    back: function() { gone = false; clearTimeout(timer); },
    open: function() { return {}; }  // What is open in this page, so that it opens there too.
  };
  window.addEventListener('online', look);
  document.addEventListener('visibilitychange', look);
  return ways;
})();
