/*
   Licensed to the Apache Software Foundation (ASF) under one or more
   contributor license agreements.  See the NOTICE file distributed with
   this work for additional information regarding copyright ownership.
   The ASF licenses this file to You under the Apache License, Version 2.0
   (the "License"); you may not use this file except in compliance with
   the License.  You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
*/
var showControllersOnly = false;
var seriesFilter = "";
var filtersOnlySampleSeries = true;

/*
 * Add header in statistics table to group metrics by category
 * format
 *
 */
function summaryTableHeader(header) {
    var newRow = header.insertRow(-1);
    newRow.className = "tablesorter-no-sort";
    var cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Requests";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 3;
    cell.innerHTML = "Executions";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 7;
    cell.innerHTML = "Response Times (ms)";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Throughput";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 2;
    cell.innerHTML = "Network (KB/sec)";
    newRow.appendChild(cell);
}

/*
 * Populates the table identified by id parameter with the specified data and
 * format
 *
 */
function createTable(table, info, formatter, defaultSorts, seriesIndex, headerCreator) {
    var tableRef = table[0];

    // Create header and populate it with data.titles array
    var header = tableRef.createTHead();

    // Call callback is available
    if(headerCreator) {
        headerCreator(header);
    }

    var newRow = header.insertRow(-1);
    for (var index = 0; index < info.titles.length; index++) {
        var cell = document.createElement('th');
        cell.innerHTML = info.titles[index];
        newRow.appendChild(cell);
    }

    var tBody;

    // Create overall body if defined
    if(info.overall){
        tBody = document.createElement('tbody');
        tBody.className = "tablesorter-no-sort";
        tableRef.appendChild(tBody);
        var newRow = tBody.insertRow(-1);
        var data = info.overall.data;
        for(var index=0;index < data.length; index++){
            var cell = newRow.insertCell(-1);
            cell.innerHTML = formatter ? formatter(index, data[index]): data[index];
        }
    }

    // Create regular body
    tBody = document.createElement('tbody');
    tableRef.appendChild(tBody);

    var regexp;
    if(seriesFilter) {
        regexp = new RegExp(seriesFilter, 'i');
    }
    // Populate body with data.items array
    for(var index=0; index < info.items.length; index++){
        var item = info.items[index];
        if((!regexp || filtersOnlySampleSeries && !info.supportsControllersDiscrimination || regexp.test(item.data[seriesIndex]))
                &&
                (!showControllersOnly || !info.supportsControllersDiscrimination || item.isController)){
            if(item.data.length > 0) {
                var newRow = tBody.insertRow(-1);
                for(var col=0; col < item.data.length; col++){
                    var cell = newRow.insertCell(-1);
                    cell.innerHTML = formatter ? formatter(col, item.data[col]) : item.data[col];
                }
            }
        }
    }

    // Add support of columns sort
    table.tablesorter({sortList : defaultSorts});
}

$(document).ready(function() {

    // Customize table sorter default options
    $.extend( $.tablesorter.defaults, {
        theme: 'blue',
        cssInfoBlock: "tablesorter-no-sort",
        widthFixed: true,
        widgets: ['zebra']
    });

    var data = {"OkPercent": 100.0, "KoPercent": 0.0};
    var dataset = [
        {
            "label" : "FAIL",
            "data" : data.KoPercent,
            "color" : "#FF6347"
        },
        {
            "label" : "PASS",
            "data" : data.OkPercent,
            "color" : "#9ACD32"
        }];
    $.plot($("#flot-requests-summary"), dataset, {
        series : {
            pie : {
                show : true,
                radius : 1,
                label : {
                    show : true,
                    radius : 3 / 4,
                    formatter : function(label, series) {
                        return '<div style="font-size:8pt;text-align:center;padding:2px;color:white;">'
                            + label
                            + '<br/>'
                            + Math.round10(series.percent, -2)
                            + '%</div>';
                    },
                    background : {
                        opacity : 0.5,
                        color : '#000'
                    }
                }
            }
        },
        legend : {
            show : true
        }
    });

    // Creates APDEX table
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [0.9999101537782261, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [1.0, 500, 1500, "03_List_Categories"], "isController": false}, {"data": [0.9998577356253705, 500, 1500, "01_Login"], "isController": false}, {"data": [1.0, 500, 1500, "02_View_Profile"], "isController": false}, {"data": [1.0, 500, 1500, "08_Verify_Canceled"], "isController": false}, {"data": [1.0, 500, 1500, "LP_3_Wrong_2"], "isController": false}, {"data": [0.9999195430042642, 500, 1500, "09_Update_Profile"], "isController": false}, {"data": [0.9998926902165273, 500, 1500, "04_Browse_Products"], "isController": false}, {"data": [1.0, 500, 1500, "LP_4_Login_Locked"], "isController": false}, {"data": [1.0, 500, 1500, "LP_2_Wrong_1"], "isController": false}, {"data": [1.0, 500, 1500, "06_Order_Detail"], "isController": false}, {"data": [0.999908445321954, 500, 1500, "05_Buy_Now"], "isController": false}, {"data": [0.9991148113591234, 500, 1500, "07_Cancel_Order"], "isController": false}, {"data": [1.0, 500, 1500, "LP_1_Login_OK"], "isController": false}]}, function(index, item){
        switch(index){
            case 0:
                item = item.toFixed(3);
                break;
            case 1:
            case 2:
                item = formatDuration(item);
                break;
        }
        return item;
    }, [[0, 0]], 3);

    // Create statistics table
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 779109, 0, 0.0, 11.540376250306778, 0, 718, 4.0, 18.0, 52.0, 161.0, 720.4959351773847, 385.3695254174523, 221.45179693763865], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["03_List_Categories", 125804, 0, 0.0, 6.389089377126318, 0, 428, 2.0, 14.0, 30.0, 74.0, 116.50870268257853, 40.7325347269171, 21.504047663093107], "isController": false}, {"data": ["01_Login", 42175, 0, 0.0, 14.2698755186722, 0, 570, 4.0, 20.0, 77.0, 205.0, 39.00946031440654, 26.470362876139532, 9.942840959043073], "isController": false}, {"data": ["02_View_Profile", 125804, 0, 0.0, 8.627730437823848, 0, 499, 3.0, 16.0, 41.0, 103.0, 116.50751579237873, 57.95348332967523, 39.44448058418373], "isController": false}, {"data": ["08_Verify_Canceled", 41743, 0, 0.0, 8.493831301056476, 0, 397, 3.0, 16.0, 40.0, 94.0, 38.76225974976275, 16.4967031246808, 13.278909655324831], "isController": false}, {"data": ["LP_3_Wrong_2", 26, 0, 0.0, 5.269230769230768, 2, 17, 3.5, 12.600000000000001, 15.949999999999996, 17.0, 0.025984461292147296, 0.007967891450912356, 0.006800620728804175], "isController": false}, {"data": ["09_Update_Profile", 24858, 0, 0.0, 15.358355459007083, 1, 564, 5.0, 22.0, 78.0, 192.40999999999985, 23.224678065675256, 6.713383503359254, 10.756783105186546], "isController": false}, {"data": ["04_Browse_Products", 125804, 0, 0.0, 13.203737560013936, 0, 587, 3.0, 19.0, 75.0, 195.0, 116.40628759026289, 140.73338284838425, 21.257788847049962], "isController": false}, {"data": ["LP_4_Login_Locked", 26, 0, 0.0, 5.5769230769230775, 2, 17, 4.5, 13.3, 15.949999999999996, 17.0, 0.025984305479490388, 0.008678352025376672, 0.0066990787564311155], "isController": false}, {"data": ["LP_2_Wrong_1", 26, 0, 0.0, 4.846153846153846, 0, 14, 4.5, 11.3, 13.299999999999997, 14.0, 0.025984565168290036, 0.007967923303557686, 0.006800647915138408], "isController": false}, {"data": ["06_Order_Detail", 125410, 0, 0.0, 10.156853520452824, 0, 454, 4.0, 18.0, 51.0, 120.0, 116.38817093033508, 49.28508463339257, 39.87164349945244], "isController": false}, {"data": ["05_Buy_Now", 125608, 0, 0.0, 15.524584421374449, 1, 584, 5.0, 21.0, 79.0, 198.0, 116.40771615378556, 35.93581935334581, 51.66534706792412], "isController": false}, {"data": ["07_Cancel_Order", 41799, 0, 0.0, 21.016148711691585, 2, 718, 7.0, 30.0, 109.0, 266.0, 38.76422625495229, 11.65955242824737, 14.263884226952818], "isController": false}, {"data": ["LP_1_Login_OK", 26, 0, 0.0, 5.346153846153845, 2, 14, 3.0, 13.0, 13.649999999999999, 14.0, 0.025984565168290036, 0.017046514995092913, 0.006699145707449774], "isController": false}]}, function(index, item){
        switch(index){
            // Errors pct
            case 3:
                item = item.toFixed(2) + '%';
                break;
            // Mean
            case 4:
            // Mean
            case 7:
            // Median
            case 8:
            // Percentile 1
            case 9:
            // Percentile 2
            case 10:
            // Percentile 3
            case 11:
            // Throughput
            case 12:
            // Kbytes/s
            case 13:
            // Sent Kbytes/s
                item = item.toFixed(2);
                break;
        }
        return item;
    }, [[0, 0]], 0, summaryTableHeader);

    // Create error table
    createTable($("#errorsTable"), {"supportsControllersDiscrimination": false, "titles": ["Type of error", "Number of errors", "% in errors", "% in all samples"], "items": []}, function(index, item){
        switch(index){
            case 2:
            case 3:
                item = item.toFixed(2) + '%';
                break;
        }
        return item;
    }, [[1, 1]]);

        // Create top5 errors by sampler
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 779109, 0, "", "", "", "", "", "", "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
