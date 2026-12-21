document.documentElement.classList.add('js');

const menu = document.querySelector('.menu');
const nav = document.getElementById('navigation');
menu.hidden = false;
function setOpen(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open', open);
}
menu.addEventListener('click', () => setOpen(!nav.classList.contains('open')));
nav.addEventListener('click', () => setOpen(false));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    setOpen(false);
    menu.focus();
  }
});

const steps = [...document.querySelectorAll('.steps details')];
if (steps.length) {
  const preview = document.getElementById('screen');
  const counter = document.getElementById('count');
  const pager = document.querySelector('.pager');
  const number = n => String(n).padStart(2, '0');
  let current = 0;
  function showStep(index) {
    current = index;
    const selected = steps[index];
    for (const step of steps) step.open = step === selected;
    preview.src = 'assets/' + selected.dataset.screen + '.webp';
    preview.alt = selected.dataset.alt;
    counter.textContent = number(index + 1) + ' / ' + number(steps.length);
    counter.setAttribute('aria-label', counter.textContent + ' ' + selected.querySelector('summary').innerText);
  }
  steps.forEach((step, index) => {
    step.querySelector('summary').addEventListener('click', event => {
      event.preventDefault();
      showStep(index);
    });
  });
  pager.hidden = false;
  for (const button of pager.querySelectorAll('button')) {
    button.addEventListener('click', () => {
      showStep((current + Number(button.dataset.move) + steps.length) % steps.length);
    });
  }
}
