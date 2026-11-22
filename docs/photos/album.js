const viewer = document.querySelector('.photo-viewer');
const photos = Array.from(document.querySelectorAll('.photo-open'));

if (viewer && photos.length && typeof viewer.showModal === 'function') {
  const viewerImage = new Image();
  viewer.querySelector('.viewer-frame').append(viewerImage);
  const viewerTitle = viewer.querySelector('#viewer-title');
  const viewerDate = viewer.querySelector('.viewer-text time');
  const viewerCaption = viewer.querySelector('.viewer-text p');
  const viewerCredit = viewer.querySelector('.photo-credit');
  const previous = viewer.querySelector('[data-step="-1"]');
  const next = viewer.querySelector('[data-step="1"]');
  let current = 0;
  let opener;

  function showPhoto(index) {
    if (index < 0 || index >= photos.length) return;
    current = index;
    const link = photos[index];
    const figure = link.closest('figure');
    const date = figure.querySelector('time');
    viewerImage.src = link.href;
    viewerImage.alt = link.querySelector('img').alt;
    viewerDate.dateTime = date.dateTime;
    viewerDate.textContent = date.textContent;
    viewerTitle.textContent = figure.querySelector('h2').textContent;
    viewerCaption.textContent = figure.querySelector('p').textContent;
    viewerCredit.textContent = figure.querySelector('.photo-credit')?.textContent || '';
    viewerCredit.hidden = !viewerCredit.textContent;
    previous.disabled = index === 0;
    next.disabled = index === photos.length - 1;
    viewer.scrollTop = 0;
  }

  photos.forEach((link, index) => {
    link.setAttribute('aria-haspopup', 'dialog');
    link.addEventListener('click', (event) => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      showPhoto(index);
      viewer.showModal();
    });
  });
  previous.addEventListener('click', () => showPhoto(current - 1));
  next.addEventListener('click', () => showPhoto(current + 1));
  viewer.addEventListener('keydown', (event) => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    showPhoto(current + (event.key === 'ArrowLeft' ? -1 : 1));
  });
  viewer.addEventListener('click', (event) => {
    if (event.target === viewer) viewer.close();
  });
  viewer.addEventListener('close', () => opener?.focus({preventScroll: true}));
}
