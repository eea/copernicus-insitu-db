$(document).ready(function () {
  const filters = ListFilters.create([
    'update_frequency', 'area', 'timeliness', 'data_policy', 'data_type',
    'copernicus_service_product', 'data_format', 'quality_control_procedure',
    'dissemination', 'requirement', 'status', 'state', 'component'
  ]);

  filters.createTable('#data', {
    "dom": "<'row'<'col-sm-12'B>>" +
      "<'row'<'col-sm-5'i><'col-sm-12'f><'col-sm-4 display-margin'l><'col-sm-8'p>>" +
      "<'row'<'col-sm-12'tr>>" +
      "<'row'<'col-sm-12'p>>",
    "buttons": [{
      extend: 'pdf',
      exportOptions: { orthogonal: 'export' },
      text: 'Save as PDF',
      filename: 'CIS2_Data',
      title: 'CIS2 Data',
      orientation: 'landscape',
      customize: function (doc) {
        const cols = [];
        const created = new Date().toDateString();
        cols[0] = { text: 'https://cis2.eea.europa.eu , ' + created, alignment: 'right', margin: [50, 10], };
        const objFooter = {};
        objFooter.columns = cols;
        doc.footer = objFooter;
      }
    },
    {
      extend: 'excel',
      filename: 'CIS2_Data.',
      title: 'CIS2 Data',
      text: 'Save as Excel',
    },
    ],
  });
});
