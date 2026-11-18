// Sunucu doğrulamasını tamamlayan, türe özgü form görünümü.
const bookType = document.getElementById('book_type');
function updateBookFields() {
  const physical = bookType.value === 'physical';
  for (const [id, active] of [['physical-fields', physical], ['ebook-fields', !physical]]) {
    const field = document.getElementById(id);
    field.hidden = !active;
    field.querySelector('input').disabled = !active;
    field.querySelector('input').required = active;
  }
}
if (bookType) {
  bookType.addEventListener('change', updateBookFields);
  updateBookFields();
}
