/* The "Add EU 27 countries" button of the data provider forms: adds the EU
   member states to the countries field, or removes them again. Loaded after
   the page's own script, which sets up the select2 fields. */
$(document).ready(function () {
  const EU_COUNTRIES = [
    'AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR',
    'DE', 'GR', 'HU', 'IE', 'IT', 'LT', 'LV', 'LU', 'MT', 'NL',
    'PL', 'PT', 'RO', 'SI', 'SK', 'ES', 'SE'
  ];
  const ADD = 'Add EU 27 countries';
  const REMOVE = 'Remove EU 27 countries';
  const button = $('#add_eu_27');
  const countries = $('select[name="countries"]');

  button.on('click', function () {
    const selected = countries.val() || [];
    if (button.val() === ADD) {
      button.val(REMOVE);
      countries.val(selected.concat(EU_COUNTRIES.filter(function (code) {
        return !selected.includes(code);
      })));
    } else {
      button.val(ADD);
      countries.val(selected.filter(function (code) {
        return !EU_COUNTRIES.includes(code);
      }));
    }
    countries.trigger('change');
  });
});
