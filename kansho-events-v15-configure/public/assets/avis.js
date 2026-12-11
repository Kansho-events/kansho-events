
(() => {
  const form = document.getElementById('review-form');
  const message = document.getElementById('review-message');
  const counter = document.getElementById('review-counter');
  const feedback = document.getElementById('review-feedback');
  const caption = document.getElementById('rating-caption');
  const labels = ['Très déçu(e)', 'Déçu(e)', 'Correct', 'Très bien', 'Excellent'];
  form.querySelectorAll('input[type="radio"]').forEach(radio => radio.addEventListener('change', () => {
    caption.textContent = `${radio.value}/5 — ${labels[Number(radio.value)-1]}`;
  }));
  const updateCounter = () => {counter.textContent = `${message.value.length.toLocaleString('fr-FR')} / 1 500 caractères`;};
  message.addEventListener('input', updateCounter); updateCounter();
  if (location.protocol === 'https:' || location.protocol === 'http:') {
    const next = document.createElement('input'); next.type = 'hidden'; next.name = '_next';
    const url = new URL(location.href); url.hash = 'laisser-un-avis'; url.search = ''; url.searchParams.set('avis','transmis');
    next.value = url.href; form.appendChild(next);
    if(new URL(location.href).searchParams.get('avis') === 'transmis') {
      feedback.textContent = 'Si l’envoi a été confirmé par FormSubmit, votre avis sera examiné avant publication.';
    }
  }
  form.addEventListener('submit', event => {
    if(location.protocol !== 'https:' && location.protocol !== 'http:') {
      event.preventDefault();
      feedback.textContent = 'Le formulaire est en mode aperçu local. Pour envoyer votre avis, ouvrez la version du site publiée en ligne.';
      return;
    }
    feedback.textContent = 'Ouverture du service sécurisé d’envoi…';
  });
})();
