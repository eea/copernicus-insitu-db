$(document).ready(function () {
  var columnIndex = $('#columns-number').data('columns-number');

  const filters = ListFilters.create(['is_network', 'provider_type', 'state', 'component', 'country']);

  var $table = $('#providers').dataTable({
    "processing": true,
    "serverSide": true,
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
    "dom": "<'row'<'col-sm-12'B>>" +
      "<'row'<'col-sm-6'i><'col-sm-6'f><'col-sm-4 display-margin'l><'col-sm-8'p>>" +
      "<'row'<'col-sm-12'tr>>" +
      "<'row'<'col-sm-12'p>>",
    "lengthMenu": [
      [10, 25, 50, -1],
      ['10 rows', '25 rows', '50 rows', 'Show all']
    ],
    "buttons": [{
      extend: 'pdf',
      text: 'Save as PDF',
      filename: 'CIS2_DataProviders',
      title: 'CIS2 Data Providers',
      orientation: 'landscape',
      exportOptions: {
        format: {
          body: function (data, row, column, node) {
            var table = $('#providers').DataTable();
            var columnName = table.column(row).header().textContent.trim();
            if (columnName === "Is network?") {
              if (data.indexOf('glyphicon-ok-circle') != -1) {
                return 'Yes';
              }
              else {
                return 'No';
              }
            }
            if (columnName === "Name") {
              var index = 0;
              if ($.parseHTML(data).length > 1) {
                index = 1
              }
              return $.parseHTML(data)[index].textContent;
            }
            if (columnName === "Phone" || columnName === "Email") {
              return $.parseHTML(data)[0].textContent;
            }
            return data;
          }
        }
      },
    },
    {
      extend: 'excel',
      filename: 'CIS2_DataProviders.',
      title: 'CIS2 Data Providers',
      text: 'Save as Excel',
      exportOptions: {
        format: {
          body: function (data, row, column, node) {
            var table = $('#providers').DataTable();
            var columnName = table.column(row).header().textContent.trim();
            if (columnName === "Is network?") {
              if (data.indexOf('glyphicon-ok-circle') != -1) {
                return 'Yes';
              }
              else {
                return 'No';
              }
            }
            if (columnName === "Name") {
              var index = 0;
              if ($.parseHTML(data).length > 1) {
                index = 1
              }
              return $.parseHTML(data)[index].textContent;
            }
            if (columnName === "Phone" || columnName === "Email") {
              return $.parseHTML(data)[0].textContent;
            }
            return data;
          }
        }
      }
    },
  ],
  "language": {
    "infoFiltered": "<span class='green-text'>(filtered from _MAX_ total records)<span>",
  },
  "stateSave": true,
  "stateSaveParams": function (_settings, data) {
    filters.save(data);
  },
  "stateLoadParams": function (_settings, data) {
    filters.load(data);
  },
  "drawCallback": function (_settings) {
    let info = $(this).closest('.dataTables_wrapper').find('.dataTables_info');
    info.toggle(this.api().page.info().recordsDisplay > 9);
  },
  "columnDefs": [
    {
      "render": function (data, _type, _row) {
        if (data) {
          return "<span class='glyphicon glyphicon-ok-circle " +
            "text-success'></span>";
        }
        else {
          return "<span class='glyphicon glyphicon-remove-circle " +
            "text-danger'></span>";
        }
      },
      "targets": [columnIndex],
      "bSortable": false
    }
  ]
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
