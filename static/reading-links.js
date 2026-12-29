// Keep the lab site open when entering a book. Once inside, navigate normally.
(() => {
  const book = /\/(?:manual|fr\/manuel|primer|fr\/precis|lab-manual|fr\/guide-labo)(?:\/|$)/;
  const inBook = /\/(?:manual|fr\/manuel|primer|fr\/precis)(?:\/|$)/.test(location.pathname);
  for (const link of document.querySelectorAll('a[href]:not([download])')) {
    if (!(link instanceof HTMLAnchorElement)) continue;
    if (!['http:', 'https:'].includes(link.protocol)) continue;
    const external = link.origin !== location.origin &&
      !['labosage.com', 'www.labosage.com'].includes(link.hostname);
    if (!external && (inBook || !book.test(link.pathname))) continue;
    link.target = '_blank';
    link.relList.add('noopener');
  }
})();
