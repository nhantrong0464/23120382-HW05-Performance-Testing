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
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [0.9540672949961299, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [0.9279050624228289, 500, 1500, "01_Login"], "isController": false}, {"data": [0.9992899777179999, 500, 1500, "05_View_Cart"], "isController": false}, {"data": [0.95847019096682, 500, 1500, "03_Product_Detail"], "isController": false}, {"data": [0.9333691346475881, 500, 1500, "06_Checkout"], "isController": false}, {"data": [0.9976415910322797, 500, 1500, "04_Add_To_Cart"], "isController": false}, {"data": [0.9423076923076923, 500, 1500, "LP_3_Wrong_2"], "isController": false}, {"data": [0.9196784357334816, 500, 1500, "07_My_Orders"], "isController": false}, {"data": [0.9615384615384616, 500, 1500, "LP_4_Login_Locked"], "isController": false}, {"data": [0.9230769230769231, 500, 1500, "LP_1_Login_OK"], "isController": false}, {"data": [0.9246610062096059, 500, 1500, "02_Search_Products"], "isController": false}, {"data": [0.9423076923076923, 500, 1500, "LP_2_Wrong_1"], "isController": false}]}, function(index, item){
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
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 549075, 0, 0.0, 145.08740882392922, 0, 2358, 28.0, 464.0, 704.0, 1145.0, 508.01236087081224, 1966.8543422286, 186.39395168961588], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["01_Login", 29156, 0, 0.0, 203.1142817944851, 0, 2318, 52.0, 630.0, 926.1499999999978, 1432.0, 26.976887924150866, 17.132885067872465, 6.875945066604859], "isController": false}, {"data": ["05_View_Cart", 86617, 0, 0.0, 46.4237158987269, 0, 682, 11.0, 138.0, 209.09999999999127, 365.0, 80.30703531425318, 551.1192490419053, 26.872743727418076], "isController": false}, {"data": ["03_Product_Detail", 86769, 0, 0.0, 144.28136776959425, 0, 2060, 37.0, 445.0, 635.0, 1014.0, 80.33638529318905, 36.198443131863556, 27.353297079254514], "isController": false}, {"data": ["06_Checkout", 86589, 0, 0.0, 189.35093372137294, 2, 2056, 53.0, 589.0, 787.0, 1145.0, 80.24982553176898, 24.754542907715805, 35.6205663955883], "isController": false}, {"data": ["04_Add_To_Cart", 86711, 0, 0.0, 55.975343382039405, 0, 934, 14.0, 169.0, 247.0, 420.0, 80.32172783744278, 23.061121078328295, 33.874435845021885], "isController": false}, {"data": ["LP_3_Wrong_2", 26, 0, 0.0, 176.5, 2, 1224, 6.0, 718.9000000000001, 1062.6499999999994, 1224.0, 0.02554624755099915, 0.0078335173154431, 0.00668593197623806], "isController": false}, {"data": ["07_My_Orders", 86328, 0, 0.0, 212.1349388379211, 0, 1869, 56.0, 687.0, 905.0, 1252.7100000000064, 80.06054063678957, 1286.929798222801, 27.72842243584482], "isController": false}, {"data": ["LP_4_Login_Locked", 26, 0, 0.0, 139.84615384615387, 2, 909, 6.0, 443.7000000000001, 777.7499999999994, 909.0, 0.025541328817102475, 0.008530404741649459, 0.006584873835659232], "isController": false}, {"data": ["LP_1_Login_OK", 26, 0, 0.0, 191.69230769230768, 2, 1128, 9.5, 816.3000000000001, 1028.9499999999996, 1128.0, 0.025563754528963242, 0.01677045284716316, 0.006590655464498336], "isController": false}, {"data": ["02_Search_Products", 86801, 0, 0.0, 203.00698148638782, 0, 2358, 51.0, 637.0, 875.0, 1305.0, 80.36727793239967, 31.920722938100777, 28.305630436070786], "isController": false}, {"data": ["LP_2_Wrong_1", 26, 0, 0.0, 178.73076923076923, 0, 1008, 6.0, 637.9000000000001, 923.2999999999997, 1008.0, 0.025551871281465657, 0.007835241779668179, 0.006687403811946089], "isController": false}]}, function(index, item){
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
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 549075, 0, "", "", "", "", "", "", "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
