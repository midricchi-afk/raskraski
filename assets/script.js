const storefrontTranslations = {
  'Kitten Garden Adventure': 'Приключения в саду котят',
  'I-Spy, mazes, and a pixel-art paper craft.': 'I-Spy, лабиринты и пиксельная бумажная поделка.',
  'I-Spy, mazes, and pixel-art crafts in one playful collection.': 'I-Spy, лабиринты и пиксельные поделки в одной игровой коллекции.',
  'Logic Mix': 'Логическая смесь',
  'A cat-shaped maze and a Connect Pattern puzzle.': 'Лабиринт в форме кошки и головоломка «Соединить узор».',
  'Kids': 'Дети',
  'Teens & Adults': 'Подростки и взрослые',
  'Connect Pattern': 'Соединить узор',
  'Logical patterns, hand-drawn details, and calm focus.': 'Логические узоры, ручная графика и спокойная концентрация.',
  'Cat-Shaped Mazes': 'Лабиринты в форме кошек',
  'Charming maze challenges for cat lovers and puzzle fans.': 'Увлекательные лабиринты для любителей кошек и головоломок.',
  'Download Free PDF': 'Скачать бесплатный PDF',
  'Buy Paperback on Amazon': 'Купить на Amazon'
};

const reverseTranslations = Object.fromEntries(
  Object.entries(storefrontTranslations).map(([english, russian]) => [russian, english])
);

document.querySelectorAll('[data-scroll]').forEach((button) => {
  button.addEventListener('click', () => {
    document.querySelector(button.dataset.scroll)?.scrollIntoView({ behavior: 'smooth' });
  });
});

const languageButtons = document.querySelectorAll('[data-language]');

function setLanguage(language) {
  document.documentElement.lang = language === 'ru' ? 'ru' : 'en';
  document.body.classList.toggle('ru-page', language === 'ru');

  document.querySelectorAll('[data-en][data-ru]').forEach((element) => {
    element.textContent = language === 'ru' ? element.dataset.ru : element.dataset.en;
  });

  const dynamicSelectors = '.free-card h3, .free-card p, .free-card .tag, .free-card a, .product-card h3, .product-card p, .product-card .tag, .product-card a';
  document.querySelectorAll(dynamicSelectors).forEach((element) => {
    const text = element.textContent.trim();

    if (language === 'ru') {
      if (storefrontTranslations[text]) {
        element.textContent = storefrontTranslations[text];
      } else {
        Object.entries(storefrontTranslations).forEach(([english, russian]) => {
          if (element.textContent.includes(english)) {
            element.textContent = element.textContent.replace(english, russian);
          }
        });
        if (/^Buy PDF \(.*€\)$/.test(element.textContent)) {
          element.textContent = element.textContent.replace('Buy PDF', 'Купить PDF');
        }
      }
    } else {
      if (reverseTranslations[text]) {
        element.textContent = reverseTranslations[text];
      } else {
        Object.entries(reverseTranslations).forEach(([russian, english]) => {
          if (element.textContent.includes(russian)) {
            element.textContent = element.textContent.replace(russian, english);
          }
        });
        if (/^Купить PDF \(.*€\)$/.test(element.textContent)) {
          element.textContent = element.textContent.replace('Купить PDF', 'Buy PDF');
        }
      }
    }
  });

  languageButtons.forEach((button) => {
    const active = button.dataset.language === language;
    button.classList.toggle('is-active', active);
    button.setAttribute('aria-pressed', String(active));
  });

  localStorage.setItem('puzzle-garden-language', language);
}

languageButtons.forEach((button) => {
  button.addEventListener('click', () => setLanguage(button.dataset.language));
});

setLanguage(localStorage.getItem('puzzle-garden-language') === 'ru' ? 'ru' : 'en');

const checkoutContactOptions = document.querySelectorAll('[data-order-contact]');
if (checkoutContactOptions.length) {
  const emailInput = document.querySelector('[data-order-email]');
  const emailLabel = document.querySelector('label[for="checkout-email"]');
  const whatsappInput = document.querySelector('[data-order-whatsapp]');
  const whatsappField = document.querySelector('[data-contact-whatsapp]');
  const updateContactFields = () => {
    const useEmail = document.querySelector('[data-order-contact]:checked')?.value === 'email';
    if (emailInput) {
      emailInput.hidden = !useEmail;
      emailInput.required = useEmail;
    }
    if (emailLabel) emailLabel.hidden = !useEmail;
    if (whatsappField) whatsappField.hidden = useEmail;
    if (whatsappInput) whatsappInput.required = !useEmail;
  };
  checkoutContactOptions.forEach((option) => option.addEventListener('change', updateContactFields));
  updateContactFields();
}

const aboutCopy = document.querySelector('#about > div:last-child');
if (aboutCopy) {
  const heading = aboutCopy.querySelector('h2');
  const paragraph = aboutCopy.querySelector('p');
  if (heading) {
    heading.dataset.en = 'Made with care, checked with attention.';
    heading.dataset.ru = 'Создано с заботой, проверено с вниманием.';
    heading.textContent = document.documentElement.lang === 'ru' ? heading.dataset.ru : heading.dataset.en;
  }
  if (paragraph) {
    paragraph.dataset.en = 'Every illustration is drawn by hand, and every puzzle is checked for clarity and a satisfying moment of discovery.';
    paragraph.dataset.ru = 'Каждая иллюстрация нарисована вручную, а каждая головоломка проверена на ясность и приятный момент открытия.';
    paragraph.textContent = document.documentElement.lang === 'ru' ? paragraph.dataset.ru : paragraph.dataset.en;
  }
}

document.querySelectorAll('[data-author-slider]').forEach((slider) => {
  const track = slider.querySelector('[data-author-track]');
  const photos = Array.from(track?.querySelectorAll('img') || []);
  const count = slider.querySelector('[data-author-count]');
  if (!track || photos.length < 2) return;

  let current = 0;
  let timer;
  const show = (index) => {
    current = (index + photos.length) % photos.length;
    track.style.transform = 'translateX(-' + (current * 50) + '%)';
    if (count) count.textContent = (current + 1) + ' / ' + photos.length;
  };
  const start = () => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches || timer) return;
    timer = window.setInterval(() => show(current + 1), 5000);
  };
  const stop = () => {
    window.clearInterval(timer);
    timer = undefined;
  };

  slider.querySelector('[data-author-prev]')?.addEventListener('click', () => show(current - 1));
  slider.querySelector('[data-author-next]')?.addEventListener('click', () => show(current + 1));
  slider.addEventListener('mouseenter', stop);
  slider.addEventListener('mouseleave', start);
  slider.addEventListener('focusin', stop);
  slider.addEventListener('focusout', start);
  slider.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft') show(current - 1);
    if (event.key === 'ArrowRight') show(current + 1);
  });
  start();
});

const backToTop = document.querySelector('[data-back-to-top]');
backToTop?.addEventListener('click', () => {
  window.scrollTo({ top: 0, behavior: 'smooth' });
});

window.addEventListener('scroll', () => {
  backToTop?.classList.toggle('is-visible', window.scrollY > 420);
}, { passive: true });

const revealTargets = document.querySelectorAll('.hero-copy, .hero-art, .header-banner, .section, .author-section, .article-card, .product-card, .free-card');
revealTargets.forEach((element) => element.classList.add('reveal'));

if ('IntersectionObserver' in window) {
  const revealObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -35px' });

  revealTargets.forEach((element) => revealObserver.observe(element));
} else {
  revealTargets.forEach((element) => element.classList.add('is-visible'));
}

const menuButton = document.querySelector('[data-menu-button]');
const nav = document.querySelector('[data-mobile-nav]');
if (menuButton && nav) {
  const setMenuOpen = (open) => {
    nav.classList.toggle('is-open', open);
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  };

  menuButton.addEventListener('click', () => {
    setMenuOpen(menuButton.getAttribute('aria-expanded') !== 'true');
  });

  nav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => setMenuOpen(false));
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') setMenuOpen(false);
  });
}

const waterBanner = document.querySelector('[data-water-banner]');
const rippleLayer = waterBanner?.querySelector('.water-ripple-layer');

if (waterBanner && rippleLayer && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
  let lastRippleTime = 0;

  waterBanner.addEventListener('pointermove', (event) => {
    const now = performance.now();
    if (now - lastRippleTime < 120) return;
    lastRippleTime = now;

    const rect = waterBanner.getBoundingClientRect();
    const ripple = document.createElement('span');
    ripple.className = 'water-ripple';
    ripple.style.left = `${event.clientX - rect.left}px`;
    ripple.style.top = `${event.clientY - rect.top}px`;
    rippleLayer.appendChild(ripple);

    ripple.addEventListener('animationend', () => ripple.remove(), { once: true });
  });
}

document.querySelectorAll('[data-book-gallery]').forEach((bookGallery) => {
  const scope = bookGallery.closest('[data-book-gallery-scope]');
  const bookLightbox = scope?.querySelector('[data-book-lightbox]');
  if (!bookLightbox) return;

  const base = bookGallery.dataset.base;
  const preview = bookGallery.querySelector('[data-gallery-image]');
  const count = bookGallery.querySelector('[data-gallery-count]');
  const largeImage = bookLightbox.querySelector('[data-lightbox-image]');
  const largeCount = bookLightbox.querySelector('[data-lightbox-count]');
  const sourceTemplate = bookGallery.querySelector('template[data-gallery-sources]');
  const sourceImages = Array.from(sourceTemplate?.content.querySelectorAll('[data-gallery-source]') || []);
  let currentSlide = 0;
  const slides = sourceImages.length
    ? sourceImages.map((image) => ({ src: image.getAttribute('src'), alt: image.alt }))
    : Array.from({ length: Number(bookGallery.dataset.imageCount || 8) }, (_, index) => ({
      src: `${base}${index + 1}.png`,
      alt: index === 0 ? 'Kittens Garden Adventures cover' : `Kittens Garden Adventures page preview ${index}`
    }));

  const showSlide = (index) => {
    const direction = index < currentSlide ? 'slide-back' : 'slide-forward';
    currentSlide = (index + slides.length) % slides.length;
    const slide = slides[currentSlide];
    preview.src = slide.src;
    preview.alt = slide.alt;
    largeImage.src = slide.src;
    largeImage.alt = slide.alt;
    [preview, largeImage].forEach((image) => {
      image.classList.remove('slide-forward', 'slide-back');
      void image.offsetWidth;
      image.classList.add(direction);
    });
    count.textContent = `${currentSlide + 1} / ${slides.length}`;
    largeCount.textContent = `${currentSlide + 1} / ${slides.length}`;
  };

  showSlide(0);
  bookGallery.querySelector('[data-gallery-prev]')?.addEventListener('click', () => showSlide(currentSlide - 1));
  bookGallery.querySelector('[data-gallery-next]')?.addEventListener('click', () => showSlide(currentSlide + 1));
  bookGallery.querySelector('[data-gallery-open]')?.addEventListener('click', () => bookLightbox.showModal());
  bookLightbox.querySelector('[data-lightbox-prev]')?.addEventListener('click', () => showSlide(currentSlide - 1));
  bookLightbox.querySelector('[data-lightbox-next]')?.addEventListener('click', () => showSlide(currentSlide + 1));
  bookLightbox.querySelector('[data-lightbox-close]')?.addEventListener('click', () => bookLightbox.close());
  bookLightbox.addEventListener('click', (event) => {
    if (event.target === bookLightbox) bookLightbox.close();
  });
  bookLightbox.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft') showSlide(currentSlide - 1);
    if (event.key === 'ArrowRight') showSlide(currentSlide + 1);
  });
});
