import os.path

from django.shortcuts import render, HttpResponse
from .forms import UserRegistrationForm
from django.contrib import messages
from .models import UserRegistrationModel, UserImageMaskModel
from django.core.files.storage import FileSystemStorage


# Create your views here.
def UserRegisterActions(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            print('Data is Valid')
            form.save()
            messages.success(request, 'You have been successfully registered')
            form = UserRegistrationForm()
            return render(request, 'UserRegistrations.html', {'form': form})
        else:
            messages.success(request, 'Email or Mobile Already Existed')
            print("Invalid form")
    else:
        form = UserRegistrationForm()
    return render(request, 'UserRegistrations.html', {'form': form})


def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginname')
        pswd = request.POST.get('pswd')
        print("Login ID = ", loginid, ' Password = ', pswd)
        try:
            check = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            status = check.status
            print('Status is = ', status)
            if status == "activated":
                request.session['id'] = check.id
                request.session['loggeduser'] = check.name
                request.session['loginid'] = loginid
                request.session['email'] = check.email
                print("User id At", check.id, status)
                return render(request, 'users/UserHome.html', {})
            else:
                messages.success(request, 'Your Account has not been activated by Admin.')
                return render(request, 'UserLogin.html')
        except Exception as e:
            print('Exception is ', str(e))
            pass
        messages.success(request, 'Invalid Login id and password')
    return render(request, 'UserLogin.html', {})


def UserHome(request):
    return render(request, 'users/UserHome.html', {})


def UserUploadImage(request):
    if request.method == 'POST':
        myfile = request.FILES['file']
        fs = FileSystemStorage()
        filename = fs.save(myfile.name, myfile)
        uploaded_file_url = fs.url(filename)
        from .utility.imagemaskedetection import image_face_mask_detection
        results_caption = image_face_mask_detection(filename)
        loginid = request.session['loginid']
        email = request.session['email']
        UserImageMaskModel.objects.create(username=loginid, email=email, filename=filename, file=uploaded_file_url)
        messages.success(request, 'Image Processed Success')
        print("File Image Name " + uploaded_file_url)
        return render(request, "users/uploadaimageform.html", {'path': uploaded_file_url})
    else:
        return render(request, 'users/uploadaimageform.html', {})


def UserStreamVideo(request):
    import subprocess
    runvalue = "detect_mask_video.py"
    subprocess.call("python " + runvalue)
    return render(request, "users/livestream.html", {})


def UserMaskResults(request):
    loginid = request.session['loginid']
    data = UserImageMaskModel.objects.filter(username=loginid)
    return render(request, "users/test_results.html", {"data": data})
