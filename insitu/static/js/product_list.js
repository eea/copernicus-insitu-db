$(document).ready(function () {
  const filters = ListFilters.create(['service', 'entity', 'component', 'group', 'status', 'area']);

  var $table = $('#products').dataTable({
    "processing": true,
    "serverSide": true,
    "dom": "<'row'<'col-sm-12'B>>" +
           "<'row'<'col-sm-6'i><'col-sm-6'f><'col-sm-4 display-margin'l><'col-sm-8'p>>" +
           "<'row'<'col-sm-12'tr>>" +
           "<'row'<'col-sm-12'p>>",
    "lengthMenu": [
      [ 10, 25, 50, -1 ],
      [ '10 rows', '25 rows', '50 rows', 'Show all' ]
    ],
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
    "language": {
      "infoFiltered": "<span class='green-text'>(filtered from _MAX_ total records)<span>"
     },
    "stateSave": true,
    "stateSaveParams": function(_settings, data){
      filters.save(data);
    },
    "stateLoadParams": function (_settings, data) {
      filters.load(data);
    },
    "ajax": {
      "url": $('#ajax-url').data('ajax-url'),
      "data": function (d) {
        filters.addTo(d);
      },
      "dataSrc": function (json) {
        filters.updateOptions(json.filters);
        return json.data;
      }
    },
    "drawCallback": function(_settings) {
      let info = $(this).closest('.dataTables_wrapper').find('.dataTables_info');
      info.toggle(this.api().page.info().recordsDisplay > 9);
    },
  }).fnFilterOnReturn();

  $(filters.selector()).on('change', function (_event) {
    let table = $table.DataTable();
    table.ajax.reload();
  });

  $('#reset-btn').on('click', function () {
    filters.reset();
    let table = $table.DataTable();
    table.state.clear();
    table.ajax.reload();
    table.search('').draw();
  });
});
