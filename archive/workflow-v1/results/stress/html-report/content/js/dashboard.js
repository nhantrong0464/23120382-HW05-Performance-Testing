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
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [0.9326512900188689, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [0.8931941560097643, 500, 1500, "01_Login"], "isController": false}, {"data": [0.9955889761264084, 500, 1500, "05_View_Cart"], "isController": false}, {"data": [0.9479132173123858, 500, 1500, "03_Product_Detail"], "isController": false}, {"data": [0.8989184538806613, 500, 1500, "06_Checkout"], "isController": false}, {"data": [0.9924481501037612, 500, 1500, "04_Add_To_Cart"], "isController": false}, {"data": [0.92, 500, 1500, "LP_3_Wrong_2"], "isController": false}, {"data": [0.879230381241773, 500, 1500, "07_My_Orders"], "isController": false}, {"data": [0.98, 500, 1500, "LP_4_Login_Locked"], "isController": false}, {"data": [0.9, 500, 1500, "LP_1_Login_OK"], "isController": false}, {"data": [0.8950988558688782, 500, 1500, "02_Search_Products"], "isController": false}, {"data": [0.9, 500, 1500, "LP_2_Wrong_1"], "isController": false}]}, function(index, item){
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
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 516194, 0, 0.0, 187.47131117370594, 0, 3618, 31.0, 579.0, 1006.0, 1785.0, 477.3576164023537, 1778.1470547177644, 175.131373018173], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["01_Login", 27447, 0, 0.0, 273.2934018289798, 0, 3592, 55.0, 943.0, 1340.0, 2141.040000000001, 25.38199687984634, 16.119637647707926, 6.46943475160146], "isController": false}, {"data": ["05_View_Cart", 81387, 0, 0.0, 54.06380625898547, 0, 1346, 11.0, 160.0, 258.0, 486.0, 75.41929726528944, 496.14987265892944, 25.23662410535322], "isController": false}, {"data": ["03_Product_Detail", 81537, 0, 0.0, 162.06693893569826, 0, 2906, 35.0, 477.0, 799.0, 1492.6199999999953, 75.45097356990438, 33.99707645203819, 25.689340552943474], "isController": false}, {"data": ["06_Checkout", 81365, 0, 0.0, 257.03556811897045, 2, 2838, 63.0, 829.0, 1168.0, 1836.0, 75.39241303904672, 23.255577885533068, 33.46375069349855], "isController": false}, {"data": ["04_Add_To_Cart", 81437, 0, 0.0, 66.540344069649, 0, 1568, 14.0, 198.0, 313.0, 580.0, 75.39639187570248, 21.647010948688013, 31.796705856154144], "isController": false}, {"data": ["LP_3_Wrong_2", 25, 0, 0.0, 182.84, 2, 1076, 10.0, 833.8000000000003, 1025.3, 1076.0, 0.025457729985132686, 0.0078063742337223276, 0.006662765269546445], "isController": false}, {"data": ["07_My_Orders", 81287, 0, 0.0, 293.17460356514664, 0, 2820, 62.0, 1015.0, 1399.0, 1985.1199999999953, 75.33535619025729, 1160.5996881985623, 26.091362051170897], "isController": false}, {"data": ["LP_4_Login_Locked", 25, 0, 0.0, 139.43999999999997, 2, 1389, 9.0, 391.6000000000003, 1115.6999999999994, 1389.0, 0.02545169116307102, 0.008500467165791298, 0.006561764127979247], "isController": false}, {"data": ["LP_1_Login_OK", 25, 0, 0.0, 291.76, 2, 2150, 15.0, 1243.6000000000006, 1928.2999999999995, 2150.0, 0.02552432059363444, 0.01674036495184071, 0.006580488903046379], "isController": false}, {"data": ["02_Search_Products", 81634, 0, 0.0, 263.00327069603327, 0, 3618, 55.0, 885.0, 1240.0, 1943.0, 75.5244496458953, 29.997303666753016, 26.59943770555882], "isController": false}, {"data": ["LP_2_Wrong_1", 25, 0, 0.0, 270.0, 0, 1780, 16.0, 1183.8000000000006, 1652.7999999999997, 1780.0, 0.025478070515146205, 0.007812611466558504, 0.00666808876763592], "isController": false}]}, function(index, item){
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
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 516194, 0, "", "", "", "", "", "", "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
