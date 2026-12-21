document.querySelectorAll('.toggle').forEach(button => {
  button.addEventListener('click', () => {
    const input = button.previousElementSibling;
    const show = input.type === 'password';
    input.type = show ? 'text' : 'password';
    button.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
    button.classList.toggle('visible', show);
  });
});
document.querySelectorAll('.toast').forEach(toast => {
  toast.querySelector('button').onclick = () => toast.remove();
  if (!toast.classList.contains('error')) setTimeout(() => toast.remove(), 5000);
});
const description = document.querySelector('#description');
if (description) {
  const count = () => document.querySelector('#count').textContent =
    description.value.length + ' / 1500';
  description.addEventListener('input', count);
  count();
}
document.querySelector('#print')?.addEventListener('click', () => window.print());
const menu = document.querySelector('#menu');
if (menu) {
  const sidebar = document.querySelector('aside');
  function toggle(open) {
    sidebar.classList.toggle('open', open);
    menu.setAttribute('aria-expanded', open);
    if (open) sidebar.querySelector('a').focus();
  }
  menu.onclick = () => toggle(!sidebar.classList.contains('open'));
  document.addEventListener('click', event => {
    if (!sidebar.contains(event.target) && !menu.contains(event.target)) toggle(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') { toggle(false); menu.focus(); }
  });
}
