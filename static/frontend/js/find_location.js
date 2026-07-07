//2021-05-12
window.lang.en = {
    "msg.searching": "searching...",
    "msg.no_results": "No Results.",
    "msg.try_later": "Error.  Please try later.",
    "msg.js_error": "System Error.",

    "type.terminal": "Terminal",
    "type.otc": "Shipping Counter",
    "type.smart": "SMARTSpot",

    "label.phone": "Phone:",
    "label.email": "Email:",
    "label.hours": "Hours:"

};
window.lang.fr = {
    "msg.searching": "recherche...",
    "msg.no_results": "Pas de résultat.",
    "msg.try_later": "Erreur. Réessayez plus tard.",
    "msg.js_error": "Erreur système.",

    "type.terminal": "Terminal",
    "type.otc": "Compteur d'expédition",
    "type.smart": "*SMARTSpot*",

    "label.phone": "Téléphone:",
    "label.email": "Courriel:",
    "label.hours": "Heures:"
};


var locations = null;
var otc = false;
var smart = false;
var terminal = false;
var lastOrigin = null;

function updateTypes() {
    otc = $("#cbLocations1").is(":checked");
    smart = $("#cbLocations2").is(":checked");
    terminal = $("#cbLocations3").is(":checked");
    var any = otc || smart || terminal;
    //$("#mapWrapper").toggle(any);
    $("#map-block").toggle(any);
}

function queryLocations(origin) {
    $("#tiledMap_locations").html("<br>" + localizeText("msg.searching"));
    $("#btnMapNearSearch").prop('disabled', true);
    TILEMAP.enableMap(globalTiledMap, false);

    //console.log("query locations: "+origin);

    var request = {
        "from_latitude": origin.lat,
        "from_longitude": origin.lng,
        "include_otc": otc,
        "include_smart_spots": smart,
        "include_terminals": terminal,
        "limit": 50,
        "within_distance": 100.0
    };
    //$(".errorBox").hide();
    lastOrigin = origin;
    queryApi(API_ROOT.ws + "/CanparAddons/searchLocations", request, locationQuerySuccess, locationQueryError);
}


var deferred_mapLoaded = jQuery.Deferred();

function locationQuerySuccess(request, response) {
    try {
        //alert("locationquery complete: "+JSON.stringify(response.location[0]));
        //console.log("locationquery complete: "+JSON.stringify(response.location[0]));
        $("#btnMapNearSearch").prop('disabled', false);
        TILEMAP.enableMap(globalTiledMap, true);

        if (response.location.length < 1) {
            tiledMap_clear();
            console.log("no results");
            if (lastOrigin != null) {
                tiledMapSettings.home = lastOrigin;
                tiledMap_centerOn(lastOrigin);
            }

            $("#tiledMap_locations").html("<br>" + localizeText("msg.no_results"));

        } else {

            locations = response.location;

            //Make sure that the map code has finished loading
            $.when(deferred_mapLoaded).then(function(map) {

                for (var a = 0; a < locations.length; a++) {
                    var loc = locations[a];
                    var address = loc.address;
                    locations[a] = address; //Replace "location" node with address.

                    var lat = loc.latitude;
                    var lng = loc.longitude;
                    console.log("latlng: " + lat + " / " + lng);
                    loc.latLng = new L.LatLng(lat, lng);

                    //console.log("latlng: " +lat+ " / " + lng);
                    address.latLng = new L.LatLng(lat, lng);
                    var type = null;
                    switch (loc.type) {
                        case 'T':
                            address.color = 'orange';
                            type = localizeText("type.terminal");
                            break;
                        case 'O':
                            address.color = 'green';
                            type = localizeText("type.otc");
                            break;
                        case 'S':
                            type = localizeText("type.smart");
                        default:
                            address.color = 'blue';
                    }



                    address.body =
                        (type == null ? "" : ("<span class='" + address.color + "'>" + type + "</span><br>")) +
                        address.address_line_1 + "<br>" +
                        address.city + " " +
                        address.province;
                    // address.province+", "+
                    // address.postal_code;
                    // //Phone, email, hours
                    if (address.phone.trim().length != 0)
                        address.body += "<br><b>" + localizeText("label.phone") + "</b> " + address.phone;
                    if (address.email.trim().length != 0)
                        address.body += "<br><b>" + localizeText("label.email") + "</b> " + address.email;
                    if (loc.operating_hours && loc.operating_hours.length != 0)
                        address.body += "<br><b>" + localizeText("label.hours") + "</b> " + loc.operating_hours;

                    address.distance = loc.distance;

                }
                tiledMap_sort(locations);

                //console.log("map: "+map + "; locations: " + locations);

                tiledMap_setAddresses(locations);

            });
        }
    } catch (e) {
        $("#tiledMap_locations").html("<br>" + localizeText("msg.js_error"));
        console.log(e);
    }
}

function locationQueryError(request, response) {
    $("#btnMapNearSearch").prop('disabled', false);
    TILEMAP.enableMap(globalTiledMap, true);
    console.log("locationquery Error: " + JSON.stringify(response));
    $("#tiledMap_locations").html("<br>" + localizeText("msg.try_later"));
}


$(function() {

    try {
        var qs = new URLSearchParams(window.location.search);

        var o = qs.get("o") != null;
        var s = qs.get("s") != null;
        var t = qs.get("t") != null;

        if (o)
            $('#cbLocations1').prop('checked', true);
        if (s)
            $('#cbLocations2').prop('checked', true);
        if (t)
            $('#cbLocations3').prop('checked', true);

        //Make sure that the map code has finished loading
        $.when(deferred_mapLoaded).then(function(map) {
            updateTypes();

            var address = qs.get("address");
            var pc = qs.get("pc");
            var autosearch = address != null;

            if (address != null)
                $("#mapAddress").val(address);
            if (pc != null)
                $("#mapPostalCode").val(pc);

            if (autosearch)
                tiledMapSettings.findStart();
        });

    } catch (e) {
        console.log(e);
    }

});