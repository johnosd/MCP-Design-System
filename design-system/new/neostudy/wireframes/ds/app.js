/* neostudy · comportamento comum das telas */
(() => {
  // ?theme=light → telas de Bancada seguem o tema; a Sala continua escura (tokens do DS)
  const q = new URLSearchParams(location.search);
  if (q.get('theme') === 'light') document.documentElement.dataset.theme = 'light';

  // Quando a tela está dentro do quadro de wireframes, informa a altura do conteúdo
  if (parent !== window) {
    // no quadro a altura do iframe acompanha o conteúdo: sem isso, 100vh realimentaria a altura
    document.documentElement.classList.add('in-frame');
    const post = () => parent.postMessage({ nsScreenHeight: document.documentElement.scrollHeight }, '*');
    new ResizeObserver(post).observe(document.body);
    addEventListener('load', post);
  }
})();
