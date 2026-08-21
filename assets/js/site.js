const menu = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.primary-nav');

if (menu && navigation) {
  menu.addEventListener('click', () => {
    const isOpen = menu.getAttribute('aria-expanded') === 'true';
    menu.setAttribute('aria-expanded', String(!isOpen));
    navigation.classList.toggle('is-open');
  });
}

const revealItems = document.querySelectorAll('.rise');
if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  revealItems.forEach((item) => observer.observe(item));
} else {
  revealItems.forEach((item) => item.classList.add('is-visible'));
}

const form = document.querySelector('.letter-form');
if (form) {
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const message = form.parentElement.querySelector('.form-message');
    if (message) message.textContent = '信已收下。我们会在合适的时候再见。';
    form.reset();
  });
}

const filterButtons = document.querySelectorAll('[data-filter]');
const filterableItems = document.querySelectorAll('[data-category]');
filterButtons.forEach((button) => {
  button.addEventListener('click', () => {
    const selected = button.dataset.filter;
    filterButtons.forEach((item) => item.classList.toggle('is-active', item === button));
    filterableItems.forEach((item) => {
      const matches = selected === 'all' || item.dataset.category === selected;
      item.classList.toggle('is-filtered', !matches);
    });
  });
});

const progress = document.querySelector('.reading-progress');
if (progress) {
  const updateProgress = () => {
    const height = document.documentElement.scrollHeight - window.innerHeight;
    progress.style.width = `${height > 0 ? (window.scrollY / height) * 100 : 0}%`;
  };
  window.addEventListener('scroll', updateProgress, { passive: true });
  updateProgress();
}
