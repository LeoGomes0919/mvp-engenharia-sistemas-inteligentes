const $ = id => document.getElementById(id);
const specs = [
  ['Area', 'Área', 'px²', 20000, 1],
  ['Convex_Area', 'Área convexa', 'px²', 20000, 1],
  ['Major_Axis_Length', 'Eixo maior', 'px', 260],
  ['Minor_Axis_Length', 'Eixo menor', 'px', 120],
  ['Perimeter', 'Perímetro', 'px', 600],
  ['Eccentricity', 'Excentricidade', '0 a <1', 0.999999],
  ['Extent', 'Ocupação', '0 a 1', 1]
];
for (const [key, title, unit, max, step] of specs) {
  const label = document.createElement('label');
  label.innerHTML = title + ' <em>' + unit + '</em>';
  const input = document.createElement('input');
  Object.assign(input, {name:key, type:'number', required:true, min:step || 0.000001,
                        max, step:step || 'any', placeholder:'—'});
  label.append(input);
  $('fields').append(label);
}
let revision = 0;
function clearResult() {
  revision++;
  $('result').textContent = 'Aguardando dados';
  $('detail').textContent = 'O modelo distingue as variedades Cammeo e Osmancik.';
}
function fill(values) {
  clearResult();
  specs.forEach(([key], i) => $('form').elements[key].value = values[i]);
}
$('a').onclick = () => fill([15231,15617,229.75,85.094,525.579,0.92888,0.5729]);
$('b').onclick = () => fill([9882,10097,161.194,78.21,392.297,0.87441,0.65906]);
$('form').onreset = $('form').oninput = clearResult;
$('form').onsubmit = async event => {
  event.preventDefault();
  const current = ++revision;
  const data = Object.fromEntries(Array.from(new FormData(event.target), ([k,v]) => [k, Number(v)]));
  $('result').textContent = 'Analisando…';
  $('detail').textContent = '';
  try {
    const response = await fetch('/api/classificar', {
      method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
    });
    const body = await response.json();
    if (revision !== current) return;
    $('result').textContent = response.ok ? body.variedade : 'Revise os dados';
    $('detail').textContent = body.erro || 'Estimativa baseada nas sete medidas informadas. Use imagens na escala da base de referência.';
  } catch {
    if (revision !== current) return;
    $('result').textContent = 'Falha na consulta';
    $('detail').textContent = 'Confira a conexão com o servidor e tente novamente.';
  }
  if (innerWidth <= 800) $('result').scrollIntoView({behavior:'smooth'});
};
