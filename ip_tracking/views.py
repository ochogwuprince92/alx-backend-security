from django.http import HttpResponse
from django.shortcuts import render
from django.contrib.auth import authenticate, login
from ratelimit.decorators import ratelimit

# Anonymous users: 5 requests/minute
@ratelimit(key='ip', rate='5/m', method='POST', block=True)
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return HttpResponse("Login successful")
        return HttpResponse("Invalid credentials", status=401)

    return render(request, "registration/login.html")
