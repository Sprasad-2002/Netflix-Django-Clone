import re
import random  # Random selection ke liye zaroori hai
from django.shortcuts import redirect, render
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.contrib import messages
from django.contrib import auth
from .models import *
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

# --- INDEX VIEW (Random Banner Logic) ---
@login_required(login_url='/')
def index(request):
    gen = Genre.objects.all()
    all_movies = Movie.objects.all()
    
    # List mein convert karke ek random movie select karenge hero section ke liye
    movies_list = list(all_movies)
    featured_movie = random.choice(movies_list) if movies_list else None
    
    context = {
        'movies': all_movies,
        'featured_movie': featured_movie, # Ab template mein featured_movie use hoga
        'genre': gen
    }
    return render(request, 'index.html', context)


def login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)
        if user and user.is_active: 
            auth.login(request, user)
            return redirect('/index')
        else:
            messages.info(request, 'Credentials Invalid !!')
            return redirect('/')
    return render(request, 'login.html')


@login_required(login_url='/')
def logout(request):
    auth.logout(request)
    return redirect('/')


@login_required(login_url='/')
def movie(request, pk):
    # get_object_or_404 use karna safe hai taaki galat UUID par server crash na ho
    movie_details = get_object_or_404(Movie, uu_id=pk)
    gen = Genre.objects.all()
    context = {'movie_details': movie_details, 'genre': gen}
    return render(request, 'movie.html', context)


def signup(request):
    if request.method == 'POST':
        email = request.POST['email']
        username = request.POST['username']
        password = request.POST['password']
        password2 = request.POST['password2']
        
        if password == password2:
            if User.objects.filter(email=email).exists():
                messages.info(request, 'Email already taken')
                return redirect('/signup')
            elif User.objects.filter(username=username).exists():
                messages.info(request, 'Username already taken')
                return redirect('/signup')
            else:
                user = User.objects.create_user(username=username, email=email, password=password)
                user.save()
                return redirect('/')
        else:
            messages.info(request, 'Password is Not Matching')
            return redirect('/signup')
    return render(request, 'signup.html')


# --- MY LIST VIEW (Optimized) ---
@login_required(login_url='/')
def my_list(request):
    gen = Genre.objects.all()
    # Seedha related movies fetch kar rahe hain
    movies = Movie.objects.filter(movielist__owner_user=request.user)
    return render(request, 'my_list.html', {'movies': movies, 'genre': gen})


@login_required(login_url='/')
def search(request):
    gen = Genre.objects.all()
    if request.method == 'POST':
        search_term = request.POST['search_term']
        movies = Movie.objects.filter(title__icontains=search_term)
        context = {'movies': movies, "search_term": search_term, 'genre': gen}
        return render(request, 'search.html', context)
    else:
        # URL mapping ke hisaab se check kar lena 'app:index' sahi hai ya 'index'
        return redirect('/index')


@login_required(login_url='/')
def genre(request, pk):
    gen = Genre.objects.all()
    movies = Movie.objects.filter(genre=pk)
    context = {'movies': movies, "movie_genre": pk, 'genre': gen}
    return render(request, 'genre.html', context)


def add_to_list(request):
    if request.method == 'POST':
        movie_url_id = request.POST.get('movie_id')
        uuid_pattern = r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
        match = re.search(uuid_pattern, movie_url_id)
        movie_id = match.group() if match else None
        
        movie = get_object_or_404(Movie, uu_id=movie_id)
        # get_or_create khud hi save kar leta hai
        movie_list, created = Movielist.objects.get_or_create(owner_user=request.user, movie=movie) 
        
        if created:
            response_data = {'status': 'success', 'message': 'Added'}
        else:
            response_data = {'status': 'info', 'message': 'Movie already in list'}
        return JsonResponse(response_data)
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)