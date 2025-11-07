const form = document.getElementById('compare-form');
const image1 = document.getElementById('image1');
const image2 = document.getElementById('image2');
const preview1 = document.getElementById('preview1');
const preview2 = document.getElementById('preview2');
const submitBtn = document.getElementById('submit-btn');
const errorBox = document.getElementById('error');
const resultBox = document.getElementById('result');
const scoreText = document.getElementById('score-text');
const diffImg = document.getElementById('diff-img');

function setPreview(input, imgEl) {
  const file = input.files && input.files[0];
  if (!file) { imgEl.src = ''; imgEl.classList.add('hidden'); return; }
  const reader = new FileReader();
  reader.onload = e => { imgEl.src = e.target.result; imgEl.classList.remove('hidden'); };
  reader.readAsDataURL(file);
}

image1.addEventListener('change', () => setPreview(image1, preview1));
image2.addEventListener('change', () => setPreview(image2, preview2));

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  errorBox.classList.add('hidden');
  errorBox.textContent = '';
  resultBox.classList.add('hidden');
  scoreText.textContent = '—';
  diffImg.src = '';

  if (!image1.files[0] || !image2.files[0]) {
    errorBox.textContent = 'Please select two image files.';
    errorBox.classList.remove('hidden');
    return;
  }

  const data = new FormData();
  data.append('image1', image1.files[0]);
  data.append('image2', image2.files[0]);

  submitBtn.disabled = true;
  submitBtn.textContent = 'Comparing…';
  try {
    const res = await fetch('/api/compare', { method: 'POST', body: data });
    const json = await res.json();
    if (!res.ok) { throw new Error(json.error || 'Request failed'); }

    scoreText.textContent = `${json.similarity_percent}% (score: ${json.similarity.toFixed(4)})`;
    diffImg.src = json.diff_png_base64;
    resultBox.classList.remove('hidden');
  } catch (err) {
    errorBox.textContent = err.message || String(err);
    errorBox.classList.remove('hidden');
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = 'Compare';
  }
});
