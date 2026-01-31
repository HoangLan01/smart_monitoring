const TAKE_PICTURE_DELAY = 10000;
const live_update = $('#live_update').val();
var i_step =0;
var newLatLng
var Tooltip = '';
$(document).ready(function () {
    setInterval(liveUpdate, TAKE_PICTURE_DELAY);
});
var isDone = true;
const liveUpdate = function () {
    if (isDone==false){
        console.log('-----------------update in progress. Igonore this one');
        return false;
    } else {
        isDone==false;
    }
    i_step = i_step+1;
    if (i_step > 10) {
        i_step = 0;
    }
    console.log(' >>=liveUpdate ');
    var feedback = $.ajax({
        url: live_update,
        method: "POST",
        async: false
    }).done(function (data, textStatus) {
        console.log(data);
        for (var key in data) {
            // console.log("key " + key + " has value " + data[key]);
            var toUpdate = document.getElementById(key);
            console.log(key);  
            if (toUpdate) {
                if (data[key].trim() != '') {
                    toUpdate.innerHTML = data[key]
                }
                console.log('-----------------update');
            } else {
                if(String(key).indexOf('vessel_') >= 0) {
                    if (window.hasOwnProperty( key )) {
                        var coord = String(data[key]).split(',');
                        var lat = parseFloat(coord[0]);
                        var lng = parseFloat(coord[1]);
                        newLatLng = new L.LatLng(lat, lng);
                        window[key].setLatLng(newLatLng).update();; 
                        Tooltip = '';
                        Tooltip += '<b>'+String(coord[2])+'</b><br>';
                        Tooltip += 'mmsi: '+String(coord[3])+'<br>';
                        Tooltip += 'EW: '+ String(coord[6])+'<br>';
                        Tooltip += 'NS: '+String(coord[7])+'<br>';
                        Tooltip += 'cog: '+String(coord[8])+'<br>';
                        Tooltip += 'spd: '+String(coord[9])+'<br>';
                        Tooltip += 'time: '+String(coord[10]);
                        window[key].bindTooltip(Tooltip);
                        var cog = parseInt(coord[8]);
                        if (cog>0){
                            var greenIcon = L.icon({ //add this new icon
                                iconUrl: '/map_arrow/'+String(cog),
                                iconSize:     [64, 64], // size of the icon
                                shadowSize:   [64, 64], // size of the shadow
                                iconAnchor:   [32, 32], // point of the icon which will correspond to marker's location
                                shadowAnchor: [4, 62],  // the same for the shadow
                                popupAnchor:  [0, -32] // point from which the popup should open relative to the iconAnchor
                            });
                            window[key].setIcon(greenIcon);
                        }
                        // the variable is defined
                    }
                } else {
                    console.log('not update');
                }
                
            }
        }
        isDone==true;
        console.log("I am from done function");
        // if (data.html.trim() != '') {
        //     // document.getElementById('camera_liveupdate').innerHTML = data.html;
        // }
    }).fail(function () {
        isDone==true;
        console.log("I am from fail function.");
    }).always(function () {
        isDone==true;
        console.log("I am from always function");
    });
}
