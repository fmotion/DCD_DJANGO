from django.shortcuts import render
from django.http import render
# Create your views here.



def home(request):
    return HttpResponse("Welcome to the Home Page!")


def about(request):
    return HttpResponse("This is the About Page.")

def students(request):
    return HttpResponse("STudents Record.")