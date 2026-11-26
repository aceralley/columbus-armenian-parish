(() => {
  const viewer = document.querySelector('.photo-viewer');
  const links = Array.from(document.querySelectorAll('a[data-photo]'));
  if (!links.length || !viewer || typeof viewer.showModal !== 'function') return;

  const gallery = document.querySelector('.event-gallery');
  const slides = gallery ? Array.from(gallery.querySelectorAll('.event-strip figure')) : [];
  const jumps = gallery ? Array.from(gallery.querySelectorAll('nav a')) : [];
  const image = viewer.querySelector('.viewer-image');
  const description = viewer.querySelector('.viewer-text');
  let index = 0;
  let opener;
  let inlineCount;

  function selectSlide(position) {
    const photoHadFocus = slides.some((slide) => slide.contains(document.activeElement));
    index = position;
    slides.forEach((slide, i) => {
      slide.hidden = i !== index;
      if (i === index) jumps[i].setAttribute('aria-current', 'true');
      else jumps[i].removeAttribute('aria-current');
    });
    if (photoHadFocus) links[index].focus({preventScroll: true});
    inlineCount.textContent = 'Photo ' + (index + 1) + ' of ' + slides.length;
  }

  function renderPhoto() {
    const link = links[index];
    const thumb = link.querySelector('img');
    image.alt = thumb.alt;
    image.src = link.href;
    viewer.querySelector('.viewer-count').textContent = 'Photo ' + (index + 1) + ' of ' + links.length;
    const caption = link.closest('figure')?.querySelector('figcaption');
    description.replaceChildren();
    if (link.dataset.caption || !caption) {
      description.textContent = link.dataset.caption || thumb.alt;
      if (link.dataset.credit) {
        const credit = document.createElement('small');
        credit.className = 'photo-credit';
        credit.textContent = link.dataset.credit;
        description.append(credit);
      }
    } else {
      for (const node of caption.childNodes) description.append(node.cloneNode(true));
    }
  }

  function move(step) {
    index = (index + step + links.length) % links.length;
    if (slides.length) selectSlide(index);
    if (viewer.open) renderPhoto();
  }

  function arrowKeys(event) {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    move(event.key === 'ArrowLeft' ? -1 : 1);
  }

  function enableSwipe(surface) {
    let start;
    surface.addEventListener('touchstart', (event) => {
      start = event.touches.length === 1 && !event.target.closest('button') ? event.touches[0] : null;
    }, {passive: true});
    surface.addEventListener('touchcancel', () => { start = null; });
    surface.addEventListener('touchend', (event) => {
      if (!start || event.touches.length) return;
      const end = event.changedTouches[0];
      const dx = end.clientX - start.clientX;
      const dy = end.clientY - start.clientY;
      start = null;
      if (Math.abs(dx) < 48 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
      event.preventDefault();
      move(dx > 0 ? -1 : 1);
    }, {passive: false});
  }

  const steps = viewer.querySelectorAll('.photo-step');
  function bindStep(button) {
    const step = button.classList.contains('previous') ? -1 : 1;
    button.hidden = links.length === 1;
    button.addEventListener('click', () => move(step));
  }
  steps.forEach(bindStep);

  if (gallery && slides.length) {
    const strip = gallery.querySelector('.event-strip');
    gallery.classList.add('gallery-ready');
    strip.removeAttribute('tabindex');
    strip.removeAttribute('aria-label');
    for (const button of steps) {
      const control = button.cloneNode(true);
      gallery.append(control);
      bindStep(control);
    }
    const nav = gallery.querySelector('nav');
    inlineCount = nav.querySelector('span');
    inlineCount.setAttribute('aria-live', 'polite');
    jumps.forEach((jump, i) => jump.addEventListener('click', (event) => {
      event.preventDefault();
      selectSlide(i);
    }));
    function selectLinkedSlide() {
      const target = slides.findIndex((slide) => '#' + slide.id === location.hash);
      if (target !== -1) selectSlide(target);
    }
    selectSlide(0);
    selectLinkedSlide();
    window.addEventListener('hashchange', selectLinkedSlide);
    gallery.addEventListener('keydown', arrowKeys);
    enableSwipe(strip);
  }

  links.forEach((link, i) => {
    link.setAttribute('aria-haspopup', 'dialog');
    link.addEventListener('click', (event) => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      index = i;
      renderPhoto();
      viewer.showModal();
    });
  });
  viewer.querySelector('.viewer-close').addEventListener('click', () => viewer.close());
  viewer.addEventListener('keydown', arrowKeys);
  viewer.addEventListener('click', (event) => {
    if (event.target === viewer || event.target === image || event.target.classList.contains('viewer-stage')) viewer.close();
  });
  viewer.addEventListener('close', () => {
    (slides.length ? links[index] : opener)?.focus({preventScroll: true});
  });
  enableSwipe(viewer.querySelector('.viewer-stage'));
})();
