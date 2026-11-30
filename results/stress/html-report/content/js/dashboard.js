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
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [0.8927395955356148, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [0.9103716683808871, 500, 1500, "03_List_Categories"], "isController": false}, {"data": [0.9008030409827812, 500, 1500, "01_Login"], "isController": false}, {"data": [0.9010473064428803, 500, 1500, "02_View_Profile"], "isController": false}, {"data": [0.9195489010216216, 500, 1500, "08_Verify_Canceled"], "isController": false}, {"data": [0.96, 500, 1500, "LP_3_Wrong_2"], "isController": false}, {"data": [0.8990481124133912, 500, 1500, "09_Update_Profile"], "isController": false}, {"data": [0.9016709729340505, 500, 1500, "04_Browse_Products"], "isController": false}, {"data": [0.92, 500, 1500, "LP_4_Login_Locked"], "isController": false}, {"data": [0.96, 500, 1500, "LP_2_Wrong_1"], "isController": false}, {"data": [0.881986878224141, 500, 1500, "06_Order_Detail"], "isController": false}, {"data": [0.8900086099765452, 500, 1500, "05_Buy_Now"], "isController": false}, {"data": [0.7894055198989423, 500, 1500, "07_Cancel_Order"], "isController": false}, {"data": [0.92, 500, 1500, "LP_1_Login_OK"], "isController": false}]}, function(index, item){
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
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 1462329, 0, 0.0, 296.0489021280497, 0, 1772, 249.0, 645.0, 756.0, 987.0, 1352.7345083379819, 724.111022486522, 416.2076759590159], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["03_List_Categories", 236259, 0, 0.0, 273.7827342027184, 0, 1338, 232.0, 591.0, 696.0, 880.0, 218.76299217483336, 76.48159296737337, 40.37715382914404], "isController": false}, {"data": ["01_Login", 79448, 0, 0.0, 285.14038112979676, 0, 1365, 242.0, 623.0, 733.0, 925.0, 73.49477614287485, 49.92741163840354, 18.75949603643194], "isController": false}, {"data": ["02_View_Profile", 236416, 0, 0.0, 284.09493012317364, 0, 1388, 244.0, 611.0, 711.0, 891.0, 218.9059333011725, 108.99787213544536, 74.19304444304525], "isController": false}, {"data": ["08_Verify_Canceled", 78209, 0, 0.0, 268.5141352018303, 0, 1382, 233.0, 565.0, 663.0, 847.0, 72.59709904929166, 30.951472296359334, 24.925640519383148], "isController": false}, {"data": ["LP_3_Wrong_2", 25, 0, 0.0, 208.16, 1, 665, 151.0, 530.2000000000002, 641.3, 665.0, 0.025476798279806583, 0.007812221347518815, 0.0066677557997931285], "isController": false}, {"data": ["09_Update_Profile", 46329, 0, 0.0, 289.6007684171895, 2, 1332, 248.0, 625.0, 736.0, 918.0, 43.32538129122336, 12.523743029494252, 20.09878990331068], "isController": false}, {"data": ["04_Browse_Products", 236090, 0, 0.0, 283.40106315388215, 0, 1394, 235.0, 627.0, 741.0, 928.0, 218.53669554077396, 264.20745027292793, 39.908556705199935], "isController": false}, {"data": ["LP_4_Login_Locked", 25, 0, 0.0, 225.68, 3, 938, 132.0, 601.4, 837.1999999999998, 938.0, 0.025461204253854317, 0.008503644389470875, 0.006564216721696816], "isController": false}, {"data": ["LP_2_Wrong_1", 25, 0, 0.0, 197.16, 1, 716, 142.0, 521.4000000000005, 700.0999999999999, 716.0, 0.025491969519761883, 0.007816873466020734, 0.00667172639775018], "isController": false}, {"data": ["06_Order_Detail", 235334, 0, 0.0, 302.11275038881064, 0, 1338, 260.0, 651.0, 744.0, 922.0, 218.3115903645082, 92.61101514428006, 74.95664388741648], "isController": false}, {"data": ["05_Buy_Now", 235773, 0, 0.0, 298.6755565734759, 2, 1383, 255.0, 651.0, 758.0, 951.0, 218.52402463913455, 67.54798746957646, 97.06846461125055], "isController": false}, {"data": ["07_Cancel_Order", 78371, 0, 0.0, 453.6709752331856, 2, 1772, 392.0, 972.0, 1115.0, 1369.0, 72.6865484764029, 21.862750908918063, 26.80200577870164], "isController": false}, {"data": ["LP_1_Login_OK", 25, 0, 0.0, 243.60000000000005, 2, 850, 198.0, 689.4000000000002, 817.3, 850.0, 0.02550289151784029, 0.016776120826579317, 0.006574964219443201], "isController": false}]}, function(index, item){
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
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 1462329, 0, "", "", "", "", "", "", "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
