import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# 🔑 Teri API Key
VALID_KEY = "Demo"

# Original API details
ORIGINAL_API_URL = "http://uersxinfo.in/api"
ORIGINAL_KEY = "newd64"

@app.route('/')
def home():
    return jsonify({
        "status": True,
        "message": "Vehicle Info API is working!",
        "developer": "@x_TRACEOWNER",
        "credit": "@x_TRACEOWNER",
        "endpoints": {
            "info": "/api?key=YOUR_KEY&type=veh_numm&term=VEHICLE_NUMBER"
        },
        "example": "/api?key=Demo&type=veh_numm&term=UP16EY3536"
    })

@app.route('/api')
def vehicle_info():
    # Get parameters
    key = request.args.get('key')
    term = request.args.get('term')
    query_type = request.args.get('type', 'veh_numm')
    
    # 🔐 Key verify
    if not key:
        return jsonify({
            "status": False,
            "error": "Missing API Key!",
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }), 400
        
    if key != VALID_KEY:
        return jsonify({
            "status": False,
            "error": "Invalid API Key!",
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }), 401
    
    if not term:
        return jsonify({
            "status": False,
            "error": "Missing 'term' parameter!",
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }), 400
    
    # Clean vehicle number
    term = term.strip().upper()
    
    # Forward to original API
    params = {
        'key': ORIGINAL_KEY,
        'type': query_type,
        'term': term
    }
    
    try:
        response = requests.get(ORIGINAL_API_URL, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        
        # 🔥 Clean response - remove unwanted fields
        if isinstance(data, dict):
            # Remove all unwanted top-level fields
            data.pop('key_details', None)
            data.pop('status_code', None)
            data.pop('http_status', None)
            data.pop('developer', None)
            data.pop('credit', None)
            
            # Clean nested data if exists
            if 'data' in data and isinstance(data['data'], dict):
                data['data'].pop('response_time_seconds', None)
                data['data'].pop('limitsInfo', None)
                data['data'].pop('cached', None)
                data['data'].pop('response_time', None)
                data['data'].pop('success', None)
            
            # Add branding
            data['developer'] = '@x_TRACEOWNER'
            data['credit'] = '@x_TRACEOWNER'
            
        return jsonify(data)
        
    except requests.exceptions.Timeout:
        return jsonify({
            "status": False,
            "error": "Server is busy! Please try again after some time.",
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }), 504
        
    except requests.exceptions.ConnectionError:
        return jsonify({
            "status": False,
            "error": "Network issue! Please check your connection.",
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }), 503
        
    except requests.exceptions.RequestException as e:
        return jsonify({
            "status": False,
            "error": "Service temporarily unavailable. Please try again later.",
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }), 500
        
    except Exception as e:
        return jsonify({
            "status": False,
            "error": "Something went wrong. Please try again later.",
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }), 500

@app.route('/api/<path:path>')
def catch_all(path):
    return jsonify({
        "status": False,
        "error": "Invalid endpoint. Use /api?key=YOUR_KEY&type=veh_numm&term=VEHICLE_NUMBER",
        "developer": "@x_TRACEOWNER",
        "credit": "@x_TRACEOWNER"
    }), 404

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "status": False,
        "error": "Endpoint not found",
        "developer": "@x_TRACEOWNER",
        "credit": "@x_TRACEOWNER"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "status": False,
        "error": "Internal server error",
        "developer": "@x_TRACEOWNER",
        "credit": "@x_TRACEOWNER"
    }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))