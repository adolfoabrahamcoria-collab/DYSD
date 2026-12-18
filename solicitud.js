const form = document.querySelector('#form');
const service = document.querySelector('#servicio');
const details = document.querySelector('#detalle');
const statusMessage = document.querySelector('#estado');
const contactLink = document.querySelector('.contact a');

document.querySelectorAll('[data-service]').forEach(link => {
  link.addEventListener('click', () => {
    service.value = link.dataset.service;
    details.focus({ preventScroll: true });
    statusMessage.textContent = '';
  });
});

form.addEventListener('input', () => {
  details.setCustomValidity('');
  statusMessage.textContent = '';
});

form.addEventListener('submit', event => {
  event.preventDefault();
  const description = details.value.trim();
  if (!description) {
    details.setCustomValidity('Escribe los detalles de tu solicitud.');
    details.reportValidity();
    return;
  }

  const message = [
    'Hola, Sol Ligero. Quiero cotizar un servicio.',
    '',
    'Servicio: ' + service.value,
    'Detalles: ' + description,
  ].join('\n');
  const whatsapp = new URL(contactLink.href);
  whatsapp.searchParams.set('text', message);
  const link = document.createElement('a');
  link.href = whatsapp.href;
  link.target = '_blank';
  link.rel = 'noopener';
  link.click();
  statusMessage.textContent = 'Revisa el mensaje en WhatsApp y envíalo cuando esté listo.';
});
