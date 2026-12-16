$(document).ready(function () {
  const filters = ListFilters.create(['service', 'entity', 'component', 'group', 'status', 'area']);

  filters.createTable('#products', {
    "buttons": [{
      extend: 'pdf',
      exportOptions: { orthogonal: 'export' },
      text: 'Save as PDF',
      filename: 'CIS2_Products',
      title: 'CIS2 Products',
      orientation: 'landscape',
      customize: function (doc){
        let cols = [];
        let created = new Date().toDateString();
        cols[0] = {text: 'https://cis2.eea.europa.eu , ' + created, alignment: 'right', margin:[50, 10], };
        let objFooter = {};
        objFooter.columns = cols;
        doc.footer=objFooter;
      }
    },
    {
      extend: 'excel',
      filename: 'CIS2_Products.',
      title: 'CIS2 Products',
      text: 'Save as Excel',
    },
    ],
  });
});
