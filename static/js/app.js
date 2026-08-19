const modal = document.querySelector('[data-modal]');
const openButtons = document.querySelectorAll('[data-modal-open]');
const closeButton = document.querySelector('[data-modal-close]');
const premierLinks = document.querySelector('[data-premier-links]');
const menuButton = document.querySelector('[data-premier-menu]');
const menuBackdrop = document.querySelector('[data-premier-backdrop]');

if (document.body.classList.contains('auth-page')) {
  window.scrollTo(0, 0);
}

const togglePremierMenu = (open) => {
  premierLinks?.classList.toggle('open', open);
  menuBackdrop?.classList.toggle('open', open);
  menuButton?.setAttribute('aria-expanded', String(open));
};

menuButton?.addEventListener('click', () => togglePremierMenu(!premierLinks?.classList.contains('open')));
menuBackdrop?.addEventListener('click', () => togglePremierMenu(false));
premierLinks?.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => togglePremierMenu(false)));

openButtons.forEach((button) => button.addEventListener('click', () => modal?.classList.add('open')));
closeButton?.addEventListener('click', () => modal?.classList.remove('open'));
modal?.addEventListener('click', (event) => {
  if (event.target === modal) modal.classList.remove('open');
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape') modal?.classList.remove('open');
});

setTimeout(() => document.querySelector('.message-stack')?.remove(), 4500);
