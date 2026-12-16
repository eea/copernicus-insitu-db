$(document).ready(function () {
  const filters = ListFilters.create([
    'dissemination', 'quality_control_procedure', 'group', 'product', 'status',
    'state', 'component'
  ]);

  var bodyProcessing = function (data, _row, column, _node) {
    if (column === 1){
      return $.parseHTML(data)[0].textContent.replace(/^\s+|\s+$/g, '');
    }
    if (column <= 10 && column >= 5) {
      let goal = $.parseHTML(data)[0].textContent;
      let breakthrough = $.parseHTML(data)[1].textContent;
      let threshold = $.parseHTML(data)[2].textContent;
      let metrics = '';
      if (goal) {
        metrics += 'Threshold: ' + '\n' + $.parseHTML(data)[0].textContent + '\n';
      }
      if (breakthrough) {
        metrics += 'Breakthrough: ' + '\n' + $.parseHTML(data)[1].textContent + '\n';
      }
      if (threshold) {
        metrics += 'Goal: ' + '\n' + $.parseHTML(data)[2].textContent + '\n';
      }
      return metrics.replace(/^\s+|\s+$/g, '');
    }
    return data;
  }
  var $table = $('#requirements').dataTable({
    "processing": true,
    "serverSide": true,
    "dom": "<'row'<'col-sm-12'B>>" +
      "<'row'<'col-sm-5'i><'col-sm-12'f><'col-sm-4 display-margin'l><'col-sm-8'p>>" +
      "<'row'<'col-sm-12'tr>>" +
      "<'row'<'col-sm-12'p>>",
    "lengthMenu": [
      [10, 25, 50, -1],
      ['10 rows', '25 rows', '50 rows', 'Show all']
    ],
    "buttons": [{
        extend: 'pdf',
        exportOptions: {
          orthogonal: 'export',
          format: {
            header: function (data, _columnIdx) {
              return data.split('<span')[0].replace(/^\s+|\s+$/g, '');
            },
            body: bodyProcessing,
          }
        },
        text: 'Save as PDF',
        filename: 'CIS2_Requirements',
        title: 'CIS2 Requirements',
        pageSize: 'A2',
        orientation: 'landscape',
        customize: function (doc) {
          let cols = [];
          let created = new Date().toDateString();
          cols[0] = { text: 'https://cis2.eea.europa.eu , ' + created, alignment: 'right', margin: [50, 10], };
          let objFooter = {};
          objFooter.columns = cols;
          doc.footer = objFooter;
          doc.content[1].table.widths = Array(doc.content[1].table.body[0].length + 1).join('*').split('');
        },
      },
        {
          extend: 'excel',
          filename: 'CIS2_Requirements.',
          title: 'CIS2 Requirements',
          text: 'Save as Excel',
          exportOptions: {
            orthogonal: 'export',
            format: {
              header: function (data, _columnIdx) {
                return data.split('<span')[0].replace(/^\s+|\s+$/g, '');
              },
              body: bodyProcessing,
            }
          },
        },
    ],
    "language": {
      "infoFiltered": "<span class='green-text'>(filtered from _MAX_ total records)<span>",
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
          function generate_div(color, data) {
            return "<div class='col-sm-12 " + color + " no-padding-left'>" + data +
              "</div>";
          }

          let threshold = data.split('T: ').pop().split(' - B: ').shift();
          let breakthrough = data.split('B: ').pop().split(' - G: ').shift();
          let goal = data.split('G: ').pop();
          return (
            generate_div('orange', threshold) +
            generate_div('blue', breakthrough) +
            generate_div('green', goal));
        },
        "targets": [5, 6, 7, 8, 9, 10],
        "bSortable": false
      }
    ]
  }).fnFilterOnReturn();

  $(filters.selector()).on(
    'change', function (_event) {
      let table = $table.DataTable();
      table.ajax.reload();
    }
  );

  $('#reset-btn').on('click', function () {
    filters.reset();
    let table = $table.DataTable();
    table.state.clear();
    table.ajax.reload();
    table.search('').draw();
  });

  $('[data-bs-toggle="popover"]').popover({
    trigger: 'hover',
    placement: 'top',
    html: true,
    template: '<div class="popover popover-width-limit" role="tooltip"><div class="popover-arrow"></div><h3 class="popover-header"></h3><div class="popover-body"></div></div>'
  });
});
