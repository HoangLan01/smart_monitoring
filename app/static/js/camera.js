const TAKE_PICTURE_DELAY = 2000;
const URL_CHECK_IN = $('#check-in').val();
const URL_QUEUE = $('#queue').val();
const URL_CAM_REMOTE = $('#cam-remote').val();

var FaceIDAudio = document.getElementById("FaceIDAudioNotify");
function playAudio() {
    FaceIDAudio.play();
}

hljs.initHighlightingOnLoad();
var fbbox = document.getElementById('feedback-box');
var j;
for (j = 0; j < 5; j++) {
    var div = document.createElement('div');
    div.setAttribute("id", 'face-box-' + j);
    div.innerHTML = '';
    fbbox.appendChild(div);
}
FaceIDAudioAdd = document.getElementById("FaceIDaddVideo");

var i = 0;
function addCamera() {
    i++;
    if (i > 4) {
        console.log(' => Reach the maximum number camera is 4!');
        return;
    }
    var playerId = 'cam' + i;
    console.log(' =>init player: ' + playerId);
    if (i == 1) {
        var video_source = '{{ config.CAMERA1_SOURCE }}';
    }
    if (i == 2) {
        var video_source = '{{ config.CAMERA2_SOURCE }}';
    }
    if (i == 3) {
        var video_source = '{{ config.CAMERA3_SOURCE }}';
    }
    if (i == 4) {
        var video_source = '{{ config.CAMERA4_SOURCE }}';
    }
    var div = document.createElement('div');
    div.setAttribute("id", playerId);
    div.setAttribute("class", "vxgplayer");
    var runtimePlayers = document.getElementById('camera' + i);
    var camwidth = runtimePlayers.offsetWidth - 40;
    div.setAttribute("width", camwidth);
    div.setAttribute("height", Math.round(camwidth * 9 / 16));
    div.setAttribute("margin", '0px');
    runtimePlayers.appendChild(div);
    vxgplayer(playerId, {
        url: '',
        nmf_path: 'media_player.nmf',
        nmf_src: '/static/vxgplayer/pnacl/Release/media_player.nmf',
        latency: 300000,
        aspect_ratio_mode: 1,
        autohide: 3,
        controls: true,
        avsync: true,
        autoreconnect: 1
    }).ready(function () {
        console.log(' =>ready player ' + playerId);
        vxgplayer(playerId).src(video_source);
        vxgplayer(playerId).play();
        console.log(' <=ready player ' + playerId);
    });
    FaceIDAudioAdd.play();
}

const handleSuccessUpdateCamRemote = function (response) {
    console.log('in handleSuccessUpdateCamRemote');
    response.forEach(function (value, index) {
        try {
            let tmp = '#cam_rm_' + (index + 1);
            $(tmp).find('img').attr('src', value.frame);
        } catch (err) {
            console.log('no of cam too much!');
        }
    });
}

function updateCamRemote() {
    $.ajax({
        type: 'get',
        url: URL_CAM_REMOTE,
        success: handleSuccessUpdateCamRemote
    });
    setTimeout(updateCamRemote, 1000);
}
var sc = 0;

// send image to server to check-in/check-out
function checkIn(imageStr) {
    $.ajax({
        type: 'POST',
        url: URL_CHECK_IN,
        data: {
            imageBase64: imageStr,
            time: new Date().getTime()
        },
        success: function (res) {
            //            data = JSON.parse(res);
            var img_element = $('#screenshot' + sc + ' img');
            var big_img_element = $('#screenshot img');
            // console.log(res.image)
            img_element.attr('src', 'data:image/jpg;base64,' + res.image);
            big_img_element.attr('src', 'data:image/jpg;base64,' + res.image);
            sc++;
            if (sc == 3) {
                sc = 0;
            }
        },
        error: function (err) { console.log('post to ' + URL_CHECK_IN + ' error') }
    });
}

const takePicture = function () {
    console.log(' >>=screen shoot ' + sc);
    const video = document.querySelector('#basic video');
    if ('srcObject' in video) {
        if (video.srcObject) {
            const img = document.querySelector('#screenshot' + sc + ' img');
            const canvas = document.createElement('canvas');
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            canvas.getContext('2d').drawImage(video, 0, 0);
            // Other browsers will fall back to image/png
            // img.src = canvas.toDataURL('image/webp');
            checkIn(canvas.toDataURL());
            // CameraShot = document.getElementById("CameraShot");
            // CameraShot.play();
            const imgzero = document.querySelector('#screenshot img');
            if (imgzero.src) {
            } else {
                imgzero.src = canvas.toDataURL();
            }
            console.log(' >>=screen shoot ready');
        } else {
            console.log(' >>=screen shoot not ready');
        }
    } else {
    }

}

$(document).ready(function () {
    // $('#feedback-log').append('<li>get_fb() ran</li>');
    updateCamRemote();
    $('#feedback-box').append('');
    get_fb();
    var sc = 0;
    setInterval(takePicture, TAKE_PICTURE_DELAY);
});
function get_fb() {
    console.log(' => AJAX');
    var feedback = $.ajax({
        url: URL_QUEUE,
        method: "POST",
        async: false
    }).done(function (data, textStatus) {
        console.log(data);
        if (data.html.trim() != '') {
            var j;
            var full = 1;
            for (var j = 4; j >= 0; j--) {
                if (document.getElementById('face-box-' + j).innerHTML == '') {
                    document.getElementById('face-box-' + j).innerHTML = data.html;
                    full = 0;
                    break;
                }
            }
            if (full == 1) {
                for (var j = 4; j >= 1; j--) {
                    document.getElementById('face-box-' + j).innerHTML = document.getElementById('face-box-' + (j - 1)).innerHTML;
                }
                j = 0;
                document.getElementById('face-box-' + j).innerHTML = data.html;
            }
            console.log('===================> name: ' + data.name);
            if (data.name != 'Unknown') {
                Sound = document.getElementById("FaceIDAudioNotify");
                Sound.play();
            } else {
                Sound = document.getElementById("FaceIDAudioUnkown");
                Sound.play();
            }

        } else if (data.html2.trim() != '') {
            if (data.name != 'Unknown') {
                Sound = document.getElementById("FaceIDAudioNotify");
                Sound.play();
            } else {
                Sound = document.getElementById("FaceIDAudioUnkown");
                Sound.play();
            }
            document.getElementById('face_repeat').innerHTML = data.html2;
        }
        setTimeout(function () { get_fb(); }, 5000);
        if (document.getElementById('faceid_infor').innerHTML != '') {
            document.getElementById('faceid_infor').innerHTML == '';
        }
        console.log("I am from done function");
    }).fail(function () {
        setTimeout(function () { get_fb(); }, 5000);
        document.getElementById('faceid_infor').innerHTML = '<div class="alert alert-warning" role="alert"> Error. Please reload this page!</div><button type="button" class="btn btn-secondary" onClick="window.location.reload()">Reload!</button>';
        console.log("I am from fail function.");
    }).always(function () {
        console.log("I am from always function");
    });
}

function handleError(error) {
    console.error('navigator.getUserMedia error: ', error);
}
const constraints = { video: true };

(function () {
    const video = document.querySelector('#basic video');
    const captureVideoButton = document.querySelector('#basic .capture-button');
    const screenshotButton = document.querySelector('#screenshot-button');
    const img = document.querySelector('#screenshot img');
    const cssFiltersButton = document.querySelector('#cssfilters-apply');


    let localMediaStream;
    const canvas = document.createElement('canvas');
    let filterIndex = 0;
    const filters = [
        'grayscale',
        'sepia',
        'blur',
        'brightness',
        'contrast',
        'hue-rotate',
        'hue-rotate2',
        'hue-rotate3',
        'saturate',
        'invert',
        ''
    ];

    function handleSuccess(stream) {
        var w_width = window.innerWidth;
        var w_height = window.innerHeight;
        var camwidth = video.offsetWidth - 40;
        // Math.round(camwidth * 9 / 16)
        // video.style.cssText = "width: "+camwidth+"px;height: "+Math.round(camwidth * w_width / w_height)+"px;";
        video.style.cssText = "width: 100%;";
        img.style.cssText = "width: 100%;";
        screenshotButton.disabled = false;
        localMediaStream = stream;
        video.srcObject = stream;
    }
    captureVideoButton.onclick = function () {
        navigator.mediaDevices.getUserMedia(constraints).
            then(handleSuccess).catch(handleError);
    };
    screenshotButton.onclick = video.onclick = function () {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        canvas.getContext('2d').drawImage(video, 0, 0);
        // Other browsers will fall back to image/png
        img.src = canvas.toDataURL('image/webp');
        //      tmp = [img.src.split(',')[1]]
        //      tmp = JSON.stringify(tmp);
        tmp = canvas.toDataURL();
        //      console.log('-------------> ' + tmp);
        $.ajax({
            type: 'post',
            url: '/saveImage',
            data: {
                imageBase64: tmp,
                id: 0
            },
            success: function () { console.log('send image success') },
            error: function () { console.log('send image fail') }
        });
    };
    cssFiltersButton.onclick = video.onclick = function () {
        console.log(' => cssFiltersButton');
        video.className = filters[filterIndex++ % filters.length];
    };
    document.querySelector('#stop-button').onclick = function () {
        video.pause();
        localMediaStream.stop();
    };
})();