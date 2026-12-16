$(document).ready(function () {
  const columnIndex = $('#columns-number').data('columns-number');

  const filters = ListFilters.create(['is_network', 'provider_type', 'state', 'component', 'country']);

  // the cells of the PDF and Excel exports: text instead of the HTML of the
  // page (Buttons 2: the arguments are data, row, column, node)
  function exportBody(data, _row, column, _node) {
    const table = $('#providers').DataTable();
    const columnName = table.column(column).header().textContent.trim();
    if (columnName === "Is network?") {
      return data.includes('bi-check-circle') ? 'Yes' : 'No';
    }
    if (columnName === "Name") {
      let index = 0;
      if ($.parseHTML(data).length > 1) {
        index = 1;
      }
      return $.parseHTML(data)[index].textContent;
    }
    if (columnName === "Phone" || columnName === "Email") {
      return $.parseHTML(data)[0].textContent;
    }
    return data;
  }

  filters.createTable('#providers', {
    "buttons": [{
      extend: 'pdf',
      text: 'Save as PDF',
      filename: 'CIS2_DataProviders',
      title: 'CIS2 Data Providers',
      orientation: 'landscape',
      exportOptions: {
        format: {
          body: exportBody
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
          body: exportBody
        }
      }
    },
    ],
    "columnDefs": [
      {
        "render": function (data, _type, _row) {
          if (data) {
            return "<span class='bi bi-check-circle text-success'></span>";
          }
          return "<span class='bi bi-x-circle text-danger'></span>";
        },
        "targets": [columnIndex],
        "bSortable": false
      }
    ],
  });
});
