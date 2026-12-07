from django.shortcuts import render
from django.http import HttpResponse, render
# Create your views here.



def home(request):
    return HttpResponse("Welcome to the Home Page!")


def about(request):
    return HttpResponse("This is the About Page.")

def students_list(request):
    return HttpResponse("STudents Record.")