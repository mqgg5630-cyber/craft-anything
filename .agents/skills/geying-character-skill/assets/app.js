
const $ = (s) => document.querySelector(s);

const buildPrompt = () => {
  const identity = $('#identity').value.trim();
  const expression = $('#expression').value.trim();
  const outfit = $('#outfit').value.trim();
  const shot = $('#shot').value.trim();
  const scene = $('#scene').value.trim();
  const action = $('#action').value.trim();

  const prompt =
`CHARACTER IDENTITY — LOCKED
${identity}

SHOT
${shot}. ${action}

EXPRESSION
${expression}

OUTFIT
${outfit}

SCENE
${scene}

CONTINUITY RULES
Preserve the same facial proportions, eye shape and spacing, nose, jawline, age, hairstyle silhouette, hairline, signature detail and overall identity from the canonical character reference. Scene, pose, wardrobe and lighting may change, but identity must not drift. Do not redesign the character.`;

  $('#promptOutput').textContent = prompt;
};

['identity','expression','outfit','shot','scene','action'].forEach(id => {
  document.getElementById(id).addEventListener('input', buildPrompt);
  document.getElementById(id).addEventListener('change', buildPrompt);
});

document.getElementById('generatePrompt').addEventListener('click', buildPrompt);

const copyText = async (text, button) => {
  try {
    await navigator.clipboard.writeText(text);
    const old = button.textContent;
    button.textContent = '已复制';
    setTimeout(() => button.textContent = old, 1300);
  } catch(e) {
    button.textContent = '复制失败';
  }
};

document.getElementById('copyPrompt').addEventListener('click', function(){
  copyText($('#promptOutput').textContent, this);
});
document.getElementById('copyInstall').addEventListener('click', function(){
  copyText('npx skills@latest add baicuya/geying-character-skill', this);
});

buildPrompt();
