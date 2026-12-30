const menu = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#main-nav');
if (menu && navigation) {
  document.documentElement.classList.add('menu-ready');
  function setMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
    navigation.classList.toggle('open', open);
  }
  menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
  navigation.addEventListener('click', (event) => {
    if (event.target.closest('a')) setMenu(false);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      menu.focus();
    }
  });
  document.addEventListener('click', (event) => {
    if (!event.target.closest('.mast')) setMenu(false);
  });
  menu.closest('header').addEventListener('focusout', (event) => {
    if (event.relatedTarget && !event.relatedTarget.closest('.mast')) setMenu(false);
  });
  matchMedia('(min-width: 901px)').addEventListener('change', () => setMenu(false));
}

// Expire parish dates at midnight in Columbus, including for visitors in another time zone.
function refreshGatherings() {
  const parts = new Intl.DateTimeFormat('en-US', {
    timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit'
  }).formatToParts(new Date());
  const value = (type) => parts.find((part) => part.type === type).value;
  const today = [value('year'), value('month'), value('day')].join('-');
  document.querySelectorAll('.eventband').forEach((band) => {
    let shown = false;
    const arrival = band.querySelector(".arrival");
    band.querySelectorAll('[data-gathering]').forEach((item) => {
      const past = item.dataset.gathering < today;
      item.hidden = past || (shown && item.classList.contains('compact'));
      if (!item.hidden) {
        if (!shown && arrival && item.nextElementSibling !== arrival) item.after(arrival);
        shown = true;
      }
    });
    band.querySelector('.event-fallback').hidden = shown;
  });
}
refreshGatherings();
// Keep an open tab in sync across midnight in Columbus.
setInterval(() => { if (!document.hidden) refreshGatherings(); }, 60000);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) refreshGatherings();
});
