const repositories = {
  rll: 'instituto-Rafael/relativity-living-light',
  raf: 'rafaelmeloreisnovo/RafGitTools',
};
const patterns = {
  pull: /^[1-9][0-9]{0,19}$/,
  commit: /^[a-f0-9]{7,40}$/i,
  'actions/runs': /^[1-9][0-9]{0,19}$/,
};
const form = document.querySelector('#locator');
const feedback = document.querySelector('#feedback');
const result = document.querySelector('#result');
form.hidden = false;
form.addEventListener('input', () => {
  result.hidden = true;
  result.removeAttribute('href');
  feedback.textContent = '';
});
form.addEventListener('submit', (event) => {
  event.preventDefault();
  const { project, kind, id } = Object.fromEntries(new FormData(form));
  const identifier = id.trim();
  if (!patterns[kind]?.test(identifier)) {
    feedback.textContent = kind === 'commit' ? 'Informe de 7 a 40 caracteres hexadecimais.' : 'Informe um número inteiro positivo de até 20 dígitos.';
    return;
  }
  result.href = `https://github.com/${repositories[project]}/${kind}/${identifier}`;
  result.hidden = false;
  feedback.textContent = 'Link gerado.';
});
const canvas = document.querySelector('#field');
function draw() {
  const ctx = canvas.getContext('2d');
  const { width, height } = canvas.getBoundingClientRect();
  const scale = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = width * scale;
  canvas.height = height * scale;
  ctx.scale(scale, scale);
  const cx = width * .77;
  const cy = height * .52;
  for (let i = 0; i < 4600; i++) {
    const angle = i * 2.3999632297;
    const radius = Math.sqrt(i / 4600) * Math.min(width * .53, height * .9);
    const arm = Math.sin(angle * 3 + radius / 42);
    const x = cx + Math.cos(angle) * radius;
    const y = cy + Math.sin(angle) * radius * .54 + (x - cx) * -.24;
    ctx.fillStyle = arm > .4 ? `rgba(215,196,255,${.16 + arm * .43})` : 'rgba(174,152,221,.12)';
    ctx.fillRect(x, y, i % 17 === 0 ? 2.5 : 1.1, i % 17 === 0 ? 2.5 : 1.1);
  }
}
draw();
window.addEventListener('resize', draw);
