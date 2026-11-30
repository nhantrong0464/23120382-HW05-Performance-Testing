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

    var data = {"OkPercent": 97.69397436107874, "KoPercent": 2.3060256389212612};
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
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [0.9732391707565288, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [0.8814000814000814, 500, 1500, "01_Login"], "isController": false}, {"data": [0.9911314952613848, 500, 1500, "05_View_Cart"], "isController": false}, {"data": [0.9787075983007931, 500, 1500, "03_Product_Detail"], "isController": false}, {"data": [0.9786191115962717, 500, 1500, "06_Checkout"], "isController": false}, {"data": [0.9835972791397218, 500, 1500, "04_Add_To_Cart"], "isController": false}, {"data": [1.0, 500, 1500, "LP_3_Wrong_2"], "isController": false}, {"data": [0.9781557480447397, 500, 1500, "07_My_Orders"], "isController": false}, {"data": [1.0, 500, 1500, "LP_4_Login_Locked"], "isController": false}, {"data": [0.9807692307692307, 500, 1500, "LP_1_Login_OK"], "isController": false}, {"data": [0.9647298781444485, 500, 1500, "02_Search_Products"], "isController": false}, {"data": [1.0, 500, 1500, "LP_2_Wrong_1"], "isController": false}]}, function(index, item){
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
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 609230, 14049, 2.3060256389212612, 74.06692382187275, 0, 812, 14.0, 256.0, 338.0, 475.0, 563.6431089881477, 2299.115949553558, 202.93583375631084], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["01_Login", 36855, 4151, 11.263057929724596, 92.04249084249051, 0, 798, 22.0, 297.0, 379.0, 512.0, 34.10034040198708, 28.107755525865095, 7.7126517768169505], "isController": false}, {"data": ["05_View_Cart", 95281, 845, 0.8868504738615254, 26.29246124620858, 0, 372, 5.0, 81.0, 122.0, 203.0, 88.36977651807443, 637.9936246792131, 29.309388529393214], "isController": false}, {"data": ["03_Product_Detail", 95574, 1565, 1.6374746269906042, 90.56858559859323, 0, 788, 19.0, 295.0, 370.0, 499.0, 88.48158184412081, 42.56936596514442, 29.634126140054178], "isController": false}, {"data": ["06_Checkout", 95272, 1565, 1.6426652111848181, 91.31482492232705, 0, 789, 19.0, 296.0, 370.0, 500.0, 88.32923388722985, 29.331749095587707, 38.98753038223819], "isController": false}, {"data": ["04_Add_To_Cart", 95411, 1565, 1.6402720860278166, 36.14129398077795, 0, 497, 7.0, 116.0, 160.0, 247.0, 88.3739584375359, 27.78146225482296, 36.918165113932766], "isController": false}, {"data": ["LP_3_Wrong_2", 26, 0, 0.0, 55.46153846153846, 0, 304, 6.5, 229.00000000000003, 287.54999999999995, 304.0, 0.025804300187378917, 0.00791264673714549, 0.0067534691896655764], "isController": false}, {"data": ["07_My_Orders", 95128, 1565, 1.6451517954755697, 98.0964489950374, 0, 783, 25.0, 309.0, 378.0, 509.0, 88.29305780889763, 1499.7232726068926, 30.42092181165376], "isController": false}, {"data": ["LP_4_Login_Locked", 26, 0, 0.0, 74.23076923076923, 0, 487, 3.0, 383.9000000000001, 483.5, 487.0, 0.025792115548677656, 0.00861416359145289, 0.006649529789893459], "isController": false}, {"data": ["LP_1_Login_OK", 26, 0, 0.0, 98.46153846153847, 1, 655, 12.5, 356.3, 560.4999999999995, 655.0, 0.025818470335074093, 0.016937552692022392, 0.00665632438326129], "isController": false}, {"data": ["02_Search_Products", 95605, 2793, 2.921395324512316, 95.00213377961522, 0, 812, 20.0, 310.0, 385.0, 516.0, 88.55758720984086, 40.13038128832509, 30.27984190032235], "isController": false}, {"data": ["LP_2_Wrong_1", 26, 0, 0.0, 78.42307692307692, 0, 422, 8.5, 362.1000000000001, 419.9, 422.0, 0.02580983314935555, 0.007914343368064103, 0.006754917269557897], "isController": false}]}, function(index, item){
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
    createTable($("#errorsTable"), {"supportsControllersDiscrimination": false, "titles": ["Type of error", "Number of errors", "% in errors", "% in all samples"], "items": [{"data": ["Don NOT_FOUND vua checkout khong xuat hien trong /api/orders/my-orders (read-after-write)", 1068, 7.601964552637198, 0.17530325164551974], "isController": false}, {"data": ["400/Bad Request", 1725, 12.278453982489857, 0.28314429689936477], "isController": false}, {"data": ["Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 11256, 80.11958146487295, 1.8475780903763768], "isController": false}]}, function(index, item){
        switch(index){
            case 2:
            case 3:
                item = item.toFixed(2) + '%';
                break;
        }
        return item;
    }, [[1, 1]]);

        // Create top5 errors by sampler
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 609230, 14049, "Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 11256, "400/Bad Request", 1725, "Don NOT_FOUND vua checkout khong xuat hien trong /api/orders/my-orders (read-after-write)", 1068, "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": ["01_Login", 36855, 4151, "Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 4151, "", "", "", "", "", "", "", ""], "isController": false}, {"data": ["05_View_Cart", 95281, 845, "Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 845, "", "", "", "", "", "", "", ""], "isController": false}, {"data": ["03_Product_Detail", 95574, 1565, "Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 1565, "", "", "", "", "", "", "", ""], "isController": false}, {"data": ["06_Checkout", 95272, 1565, "400/Bad Request", 1048, "Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 517, "", "", "", "", "", ""], "isController": false}, {"data": ["04_Add_To_Cart", 95411, 1565, "Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 888, "400/Bad Request", 677, "", "", "", "", "", ""], "isController": false}, {"data": [], "isController": false}, {"data": ["07_My_Orders", 95128, 1565, "Don NOT_FOUND vua checkout khong xuat hien trong /api/orders/my-orders (read-after-write)", 1068, "Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 497, "", "", "", "", "", ""], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": ["02_Search_Products", 95605, 2793, "Non HTTP response code: java.net.BindException/Non HTTP response message: Address already in use: getsockopt", 2793, "", "", "", "", "", "", "", ""], "isController": false}, {"data": [], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
