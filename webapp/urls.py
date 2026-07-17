from django.urls import path
from . import views

urlpatterns = [
	path('register/', views.registerPage, name="register"),
	path('login/', views.loginPage, name="login"),
	path('logout/', views.logoutUser, name="logout"),
	path('', views.home, name="home"),
	path("home1",views.home1,name='home1'),
    path("productss", views.productss, name='productss'),
    path("movies", views.movies, name='movies'),
    path("yt_links", views.yt_links, name='yt_links'),
    path("feedback", views.feedback, name='feedback'),
    path("services", views.services, name='services'),
    path("predict",views.predict,name='predict'),
	path('chatbot1/', views.chatbot_page, name='chatbot_page'),  # Route to render chatbot.html
	path("chatbot-response", views.chatbot_response, name="chatbot-response"),
	path("feedback/", views.feedback_view, name="feedback"),
    path("assessment_view/", views.assessment_view, name="assessment_view"),
    path('result/', views.result_view, name='result'),
    path("movies1", views.movies1, name='movies1'),
    path('chatbot/', views.chatbot_view, name='chatbot')
]


