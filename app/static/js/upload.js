const URL_ADD_DATA = $('#add-data').val();

$(document).ready(function () {
    action();

    $('#btn-submit').click(addData);
});

function addData(e){
    let email = $('#email').val();
    let name = $('#name').val();
    let department = $('#department').val();
    let phone = $('#phone').val();
    let images = [];
    $('.image-data').each(function(index){
        images.push($(this).attr('src').split(',')[1]);
        console.log(images);
    });
    user_id = $('#user_id').val();
    data = {
        user_id: user_id,
        images: JSON.stringify(images),
//        email: email,
//        phone: phone,
//        name: name,
//        department: department
    }
    console.log(data)
    for (var key in data){
        if (data[key] == '' || data[key] == '[]'){
            $('.alert-warning').css('display', 'block');
            setTimeout(function(){$('.alert-warning').css('display', 'none');}, 3000);
            return;
        }
    }
    $.ajax({
        type: 'POST',
        url: URL_ADD_DATA,
        data: data,
        success: function(rs){
            if (rs.result){
            console.log('send image success')
                $('.alert-success').css('display', 'block');
                setTimeout(function(){$('.alert-success').css('display', 'none');}, 3000);
            } else {
                $('.alert-warning').html('No face in your photo!')
                $('.alert-warning').css('display', 'block');
                setTimeout(function(){$('.alert-warning').css('display', 'none');}, 3000);
            }
        },
        error: function (){
            console.log('send image fail')
            $('.alert-warning').css('display', 'block');
            setTimeout(function(){$('.alert-warning').css('display', 'none');}, 3000);
        }
    });
}

function deleteImage(event){
    console.log($(this));
    $($(this).parents()[1]).remove();
    $('#total-image').text(parseInt($('#total-image').text()) - 1);
}

function handleError(error) {
    console.error('navigator.getUserMedia error: ', error);
}
const constraints = { video: true };

function action() {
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
//      img.style.cssText = "width: 100%;";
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
//      img.src = canvas.toDataURL('image/webp');
//      tmp = [img.src.split(',')[1]]
//      tmp = JSON.stringify(tmp);
      let tmp = canvas.toDataURL();
      if (tmp != 'data:,'){
          let newImage = `
            <div style="width: 100%; padding: 10px;">
                <img class="image-data" src=${tmp} width="100%">
                <div class="overlay">
                    <button class="btn btn-delete" style="width: 100%;"><i class="fa fa-trash"></i></button>
                </div>
            </div>
          `;
          $('#image').prepend(newImage);
          $('.btn-delete:first').click(deleteImage);
          $('#total-image').text(parseInt($('#total-image').text()) + 1);
      }
//      console.log('-------------> ' + tmp);

    };
    cssFiltersButton.onclick = video.onclick = function () {
      console.log(' => cssFiltersButton');
      video.className = filters[filterIndex++ % filters.length];
    };
//    document.querySelector('#stop-button').onclick = function () {
//      video.pause();
//      localMediaStream.stop();
//    };
}