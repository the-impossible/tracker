/** TileMap, Leafletjs and related functions for mapping and geocoding.
 * Author: Keith Borgmann
 * Date: 2021-03-29
 *
 * GoogleMaps Plugin: https://gitlab.com/IvanSanchez/Leaflet.GridLayer.GoogleMutant
 */

//TODO: rename to canpar_tilemap.js
var TILEMAP = {}; //Global object

var DISABLE_MAP = false; //For development only
TILEMAP.GEO_PROVIDER = "nominatim";
TILEMAP.BROWSER_ACCURACY_THRESHOLD = 1000;
//var BROWSER_ACCURACY_THRESHOLD = 10000000000000;

var OSM_ATTRIBUTION = 'Map data © <a href=\"https://openstreetmap.org\">OpenStreetMap</a> contributors';
var OSM_URL = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png';

try {

    TILEMAP.getGeocoder = function() {

        var geocoder = L.Control.Geocoder.nominatim();
        if (geocoder == null) {
            alert("Unknown GeoProvider: " + TILEMAP.GEO_PROVIDER);
            return null;
        } else {
            return geocoder;
        }
        /*if (TILEMAP.GEO_PROVIDER=="nominatim") {
            return new L.Control.Geocoder.nominatim();
        }
        alert("Unknown GeoProvider: "+TILEMAP.GEO_PROVIDER);
        //console.log("Unknown GeoProvider: "+TILEMAP.GEO_PROVIDER);
        return null;
        */

    }
    TILEMAP.getTileMap = function(minZoom, maxZoom) {

        return new L.TileLayer(OSM_URL, {
            minZoom: minZoom,
            maxZoom: maxZoom,
            attribution: OSM_ATTRIBUTION
        });
    }

    /*TILEMAP.getAddresses = function(street, city, prov, pc) {
        console.log("DEPRECATED: " +getAddresses);
        var addresses = [];
        if (street.length==0||city.length==0||prov.length==0)
            return addresses;
        if (pc.length==0) {
            addresses.push(street+" "+city+" "+prov);
        } else {
            addresses.push(street+" "+city+" "+prov + " "+pc);
            if (TILEMAP.GEO_PROVIDER=="nominatim") {	//nominatim is bad with postal-codes
                addresses.push(street+" "+city+" "+prov);
            }
        }
        return addresses;
    }*/
    TILEMAP.getGeoAddresses_addressPc = function(adrs, pc) {
        //alert("Inside getGeoAddresses_addressPc  TILEMAP.GEO_PROVIDER :"+TILEMAP.GEO_PROVIDER);
        if (TILEMAP.GEO_PROVIDER == "nominatim") {
            if (adrs.trim().length > 0 && !adrs.toLowerCase().includes("canada"))
                adrs += " Canada";
        }
        var addresses = [];
        if (adrs.length == 0) {
            //alert("adrs.length :"+adrs.length + adrs);
            return addresses;
        }

        if (pc.length == 0) {
            addresses.push(adrs);
        } else {
            addresses.push(adrs + " " + pc);
            if (TILEMAP.GEO_PROVIDER == "nominatim") { //nominatim is bad with postal-codes
                addresses.push(adrs);
            }
        }
        //alert("adrs.length :"+adrs.length + adrs);

        return addresses;
    }


    //Attempt multiple variants of the address, until one found
    TILEMAP.multiGeocodeLookup = function(addresses, onSuccess, onFail) {
        var addressQuery = addresses[0];
        addresses.shift();

        var xmlhttp = new XMLHttpRequest();
        var url = "https://nominatim.openstreetmap.org/search?format=json&limit=8&q=" + addressQuery.trim();
        xmlhttp.onreadystatechange = function() {
            if (this.readyState == 4 && this.status == 200) {
                var myArr = JSON.parse(this.responseText);

                //alert("responseText :"+this.responseText + myArr.length);

                if (myArr.length > 0) {
                    //alert("lat :"+myArr[0].lat +" lon :"+myArr[0].lon);
                    origin = new L.LatLng(myArr[0].lat, myArr[0].lon);

                    onSuccess(origin);
                } else {
                    //alert("Unable to find your address.");
                    onFail();
                    //intEndSearch($('#selectLanguage').text()=="EN"?"Impossible de trouver votre adresse.":"Unable to find your address.", "");
                }
            }
            //else
            //	alert("Unable to find your address.");
            // intEndSearch($('#selectLanguage').text()=="EN"?"Impossible de trouver votre adresse.":"Unable to find your address.", "");
        };
        xmlhttp.open("GET", url, true);
        xmlhttp.send();
    }




    TILEMAP.getBrowserLocation = function(onSuccess, onFail) {
        if (navigator.geolocation) {
            var geo = navigator.geolocation;
            navigator.geolocation.getCurrentPosition(
                function(position) {
                    // alert("Latitude: " + position.coords.latitude +
                    // 	"\nLongitude: " + position.coords.longitude +
                    // 	"\naccuracy : " + position.coords.accuracy+"m" );

                    //console.log("Latitude: " + position.coords.latitude +
                    //	"\nLongitude: " + position.coords.longitude +
                    //	"\naccuracy : " + position.coords.accuracy+"m" );

                    if (position.coords.accuracy < TILEMAP.BROWSER_ACCURACY_THRESHOLD) {
                        var origin = new L.LatLng(position.coords.latitude, position.coords.longitude);
                        //console.log("origin: "+ origin);
                        //console.log(position);
                        onSuccess(origin);
                    } else {
                        if (typeof(onFail) == 'function')
                            onFail("Unable to get accurate location(" + TILEMAP.BROWSER_ACCURACY_THRESHOLD + "m): " + position.coords.accuracy + "m");
                    }

                },
                function(position) {
                    if (typeof(onFail) == 'function')
                        onFail(position.message);
                });
        } else {
            if (typeof(onFail) == 'function')
                onFail("Geolocation is not supported by this browser.");
        }
    }

    //Source: https://gis.stackexchange.com/questions/54454/disable-leaflet-interaction-temporary
    TILEMAP.enableMap = function(map, enable) {
        if (enable != false) {
            map.dragging.enable();
            map.touchZoom.enable();
            map.doubleClickZoom.enable();
            map.scrollWheelZoom.enable();
            map.boxZoom.enable();
            map.keyboard.enable();
            if (map.tap) map.tap.enable();
            //document.getElementById('map').style.cursor='grab';
        } else {
            map.dragging.disable();
            map.touchZoom.disable();
            map.doubleClickZoom.disable();
            map.scrollWheelZoom.disable();
            map.boxZoom.disable();
            map.keyboard.disable();
            if (map.tap) map.tap.disable();
            //document.getElementById('map').style.cursor='default';
        }
    }

    //map.addControl( new TILEMAP.FullScreenControl({address: '<address>'}) );
    TILEMAP.fullMapUrl = "https://maps.google.com?q=";
    TILEMAP.FullScreenControl = L.Control.extend({
        options: {
            position: 'topright',
            address: "abc"
        },
        onAdd: function(map) {
            var container = L.DomUtil.create('input');
            container.type = "button";
            container.title = "Large Map";
            container.style.width = '25px';
            container.style.height = '25px';
            container.style.padding = '0px';
            container.style.backgroundImage = "url('/content/images/map/icon-fullscreen.png')";
            container.style.backgroundRepeat = "no-repeat";
            container.style.backgroundPosition = "left top";
            container.style.border = "none";

            this.map = map;

            var options = this.options;

            container.onclick = function() {
                var url = TILEMAP.fullMapUrl + encodeURIComponent(options['address']);
                try {
                    if (window.localize.lang === "fr")
                        url += "&hl=fr";
                } catch (e) {}
                window.open(url, '_blank');
            }
            return container;
        }

    });


    //Source (modified): https://gist.github.com/comp615/2288108
    L.NumberedDivIcon = L.Icon.extend({
        options: {
            icon: 'marker-plain.png',
            shadow: 'marker-shadow.png',
            number: '',
            iconUrl: null,
            shadowUrl: null,
            iconSize: new L.Point(25, 41),
            iconAnchor: new L.Point(13, 41),
            popupAnchor: new L.Point(0, -33),
            /*className: 'leaflet-div-icon'*/
        },

        createIcon: function() {
            var iconUrl = this.options['iconUrl'];
            if (iconUrl == null)
                //iconUrl = L.NumberedDivIcon.iconRoot+this.options['icon'];
                iconUrl = TILEMAP.iconRoot + this.options['icon'];
            if (this.options['shadowUrl'] == null)
                //this.options['shadowUrl'] = L.NumberedDivIcon.iconRoot+this.options['shadow'];
                this.options['shadowUrl'] = TILEMAP.iconRoot + this.options['shadow'];

            var div = document.createElement('div');
            var img = this._createImg(iconUrl);
            var numdiv = document.createElement('div');
            numdiv.setAttribute("class", "number");
            numdiv.innerHTML = this.options['number'] || '';
            div.appendChild(img);
            div.appendChild(numdiv);
            this._setIconStyles(div, 'icon');
            return div;
        },

    });

    TILEMAP.iconRoot = '';

} catch (e) {
    console.log(e);
}