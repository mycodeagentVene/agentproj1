from flask import render_template, request, redirect, url_for, flash
from app.main import main_bp
from app.utils.weather import get_weather_for_city


@main_bp.route('/')
def index():
    """Display search form"""
    return render_template('index.html')


@main_bp.route('/search', methods=['POST'])
def search():
    """Handle city search and fetch weather"""
    city = request.form.get('city', '').strip()
    
    if not city:
        flash('Please enter a city name', 'warning')
        return redirect(url_for('main.index'))
    
    # Fetch weather data
    weather_data = get_weather_for_city(city)
    
    if 'error' in weather_data:
        flash(weather_data['error'], 'danger')
        return redirect(url_for('main.index'))
    
    # Store in session-like data and redirect to results
    return redirect(url_for('main.weather', city=weather_data.get('city')))


@main_bp.route('/weather/<city>')
def weather(city):
    """Display weather for a city"""
    weather_data = get_weather_for_city(city)
    
    if 'error' in weather_data:
        flash(weather_data['error'], 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('weather.html', weather=weather_data)
