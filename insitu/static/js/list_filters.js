/* The filter dropdowns of the list pages (products, requirements, data, data
   providers). A filter is a <select> whose id is the querystring parameter.
   The selected values are kept in the URL and in the table's saved state,
   sent with every request, and the options are replaced by the ones of the
   response (the values of the filtered records). */
var ListFilters = (function () {
  function fromUrl() {
    var values = {};
    window.location.search.substring(1).split('&').forEach(function (param) {
      if (!param) {
        return;
      }
      var parts = param.split('=');
      values[parts[0]] = decodeURIComponent(parts[1]);
    });
    return values;
  }

  function isSet(value) {
    return value && value !== 'All';
  }

  function Filters(keys) {
    this.keys = keys;
    this.initial = fromUrl();
    const initial = this.initial;
    Object.keys(initial).forEach(function (key) {
      $('#' + key).val(initial[key]);
    });
  }

  // '#a,#b,...': all the dropdowns, for jQuery
  Filters.prototype.selector = function () {
    return this.keys.map(function (key) { return '#' + key; }).join(',');
  };

  // Adds the selected values to `data` (a request, a saved state).
  Filters.prototype.addTo = function (data) {
    this.keys.forEach(function (key) {
      data[key] = $('#' + key).val();
    });
    return data;
  };

  // DataTables stateSaveParams: saves the values, and shows them in the URL.
  Filters.prototype.save = function (data) {
    this.addTo(data);
    var params = this.keys.filter(function (key) {
      return isSet(data[key]);
    }).map(function (key) {
      return key + '=' + encodeURIComponent(data[key]);
    });
    if (params.length) {
      window.history.pushState({}, '', '?' + params.join('&'));
    } else {
      window.history.pushState({}, '', window.location.pathname);
    }
  };

  // DataTables stateLoadParams: the URL wins over the saved state.
  Filters.prototype.load = function (data) {
    Object.assign(data, this.initial);
    this.keys.forEach(function (key) {
      $('#' + key).val(data[key]);
    });
  };

  // Replaces the options of the dropdowns with the ones of the response.
  Filters.prototype.updateOptions = function (options) {
    $.each(options || {}, function (key, optionData) {
      var select = $('#' + key);
      select.find('option').remove();
      select.append($('<option>', {value: 'All', text: 'All'}));
      $.each(optionData.options, function (_i, option) {
        var label = option;
        if (typeof option === 'boolean') {
          label = option ? 'Yes' : 'No';
        }
        // built as DOM nodes: the options are user-entered names, never parsed as HTML
        select.append($('<option>', {
          value: option,
          text: label,
          selected: String(option) === String(optionData.selected)
        }));
      });
    });
  };

  // Sets every dropdown back to 'All'.
  Filters.prototype.reset = function () {
    $(this.selector()).val('All');
  };

  // The DataTables options shared by the lists: the records come from the
  // server with the selected filters, the state (page, search, filters) is
  // saved. `options` are the list's own (columns, buttons...).
  Filters.prototype.tableOptions = function (options) {
    const filters = this;
    return $.extend({
      "processing": true,
      "serverSide": true,
      "dom": "<'row'<'col-sm-12'B>>" +
        "<'row'<'col-sm-6'i><'col-sm-6'f><'col-sm-4 display-margin'l><'col-sm-8'p>>" +
        "<'row'<'col-sm-12'tr>>" +
        "<'row'<'col-sm-12'p>>",
      "lengthMenu": [
        [10, 25, 50, -1],
        ['10 rows', '25 rows', '50 rows', 'Show all']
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
    }, options);
  };

  // Creates the list's table: searched on Enter, reloaded when a filter
  // changes; the reset button clears the filters, the search and the saved
  // state.
  Filters.prototype.createTable = function (selector, options) {
    const filters = this;
    const $table = $(selector).dataTable(this.tableOptions(options)).fnFilterOnReturn();

    $(this.selector()).on('change', function (_event) {
      $table.DataTable().ajax.reload();
    });

    $('#reset-btn').on('click', function () {
      filters.reset();
      let table = $table.DataTable();
      table.state.clear();
      table.ajax.reload();
      table.search('').draw();
    });
    return $table;
  };

  return {
    create: function (keys) {
      return new Filters(keys);
    }
  };
})();
