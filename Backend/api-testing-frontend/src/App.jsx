// frontend/src/App.jsx
import { useState, useEffect, useRef } from 'react';
import { GoogleMap, LoadScript, Marker, Polyline, DirectionsRenderer } from '@react-google-maps/api';
import axios from 'axios';
import './App.css';

const GOOGLE_MAPS_API_KEY = 'AIzaSyAA1xkYOqsYUZ33rYuCvdXqj7GBp0koe2Y';
const API_BASE_URL = 'http://localhost:8000';

// Default locations για testing
const DEFAULT_START = {
    name: 'Σύνταγμα',
    address: 'Πλατεία Συντάγματος, Αθήνα',
    lat: 37.9755,
    lng: 23.7348
};

const EXAMPLE_DESTINATIONS = [
    { name: 'Ακρόπολη', address: 'Ακρόπολη Αθηνών', lat: 37.9715, lng: 23.7267 },
    { name: 'ΣΕΦ', address: 'Στάδιο Ειρήνης και Φιλίας, Πειραιάς', lat: 37.9473, lng: 23.6905 }
];

function App() {
    const [startLocation, setStartLocation] = useState(DEFAULT_START);
    const [destinations, setDestinations] = useState(EXAMPLE_DESTINATIONS);
    const [routeData, setRouteData] = useState(null);
    const [loading, setLoading] = useState(false);
    const [realTimeMode, setRealTimeMode] = useState(false);
    const [lastUpdate, setLastUpdate] = useState(null);
    const wsRef = useRef(null);

    const mapContainerStyle = {
        width: '100%',
        height: '600px'
    };

    const center = {
        lat: startLocation.lat || 37.9838,
        lng: startLocation.lng || 23.7275
    };

    // Optimize Route
    const optimizeRoute = async () => {
        setLoading(true);
        try {
            const response = await axios.post(`${API_BASE_URL}/api/optimize-route`, {
                start_location: startLocation,
                destinations: destinations,
                departure_time: new Date().toISOString()
            });

            setRouteData(response.data);
            setLastUpdate(new Date());
        } catch (error) {
            console.error('Error optimizing route:', error);
            alert('Σφάλμα στον υπολογισμό διαδρομής. Έλεγξε το API key και το backend.');
        } finally {
            setLoading(false);
        }
    };

    // Real-time updates με WebSocket
    const startRealTimeUpdates = () => {
        if (wsRef.current) {
            wsRef.current.close();
        }

        const ws = new WebSocket(`ws://localhost:8000/ws/eta-updates`);

        ws.onopen = () => {
            console.log('WebSocket connected');
            ws.send(JSON.stringify({
                start_location: startLocation,
                destinations: destinations
            }));
            setRealTimeMode(true);
        };

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            setRouteData(data.eta_data);
            setLastUpdate(new Date(data.timestamp));
        };

        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };

        ws.onclose = () => {
            console.log('WebSocket disconnected');
            setRealTimeMode(false);
        };

        wsRef.current = ws;
    };

    const stopRealTimeUpdates = () => {
        if (wsRef.current) {
            wsRef.current.close();
            wsRef.current = null;
        }
        setRealTimeMode(false);
    };

    useEffect(() => {
        return () => {
            if (wsRef.current) {
                wsRef.current.close();
            }
        };
    }, []);

    // Add destination
    const addDestination = () => {
        const name = prompt('Όνομα προορισμού:');
        const address = prompt('Διεύθυνση:');
        if (name && address) {
            setDestinations([...destinations, { name, address }]);
        }
    };

    // Remove destination
    const removeDestination = (index) => {
        setDestinations(destinations.filter((_, i) => i !== index));
    };

    return (
        <div className="App">
            <header>
                <h1>🚗 ETA Route Optimizer</h1>
                <p>Βελτιστοποίηση Διαδρομής με Real-time Updates</p>
            </header>

            <div className="container">
                <div className="sidebar">
                    <div className="section">
                        <h2>📍 Αφετηρία</h2>
                        <div className="location-info">
                            <strong>{startLocation.name}</strong>
                            <p>{startLocation.address}</p>
                        </div>
                    </div>

                    <div className="section">
                        <h2>🎯 Προορισμοί</h2>
                        {destinations.map((dest, index) => (
                            <div key={index} className="destination-item">
                                <div>
                                    <strong>{dest.name}</strong>
                                    <p>{dest.address}</p>
                                </div>
                                <button onClick={() => removeDestination(index)} className="btn-remove">✕</button>
                            </div>
                        ))}
                        <button onClick={addDestination} className="btn-add">+ Προσθήκη Προορισμού</button>
                    </div>

                    <div className="section">
                        <h2>⚙️ Ενέργειες</h2>
                        <button
                            onClick={optimizeRoute}
                            disabled={loading || realTimeMode}
                            className="btn-primary"
                        >
                            {loading ? 'Υπολογισμός...' : 'Βελτιστοποίηση Διαδρομής'}
                        </button>

                        {!realTimeMode ? (
                            <button
                                onClick={startRealTimeUpdates}
                                className="btn-secondary"
                                disabled={!routeData}
                            >
                                🔄 Έναρξη Real-time Updates (10s)
                            </button>
                        ) : (
                            <button
                                onClick={stopRealTimeUpdates}
                                className="btn-danger"
                            >
                                ⏸ Διακοπή Real-time Updates
                            </button>
                        )}
                    </div>

                    {routeData && (
                        <div className="section results">
                            <h2>📊 Αποτελέσματα</h2>
                            <div className="result-item">
                                <span>Βέλτιστη Σειρά:</span>
                                <strong>{routeData.optimized_order.join(' → ')}</strong>
                            </div>
                            <div className="result-item">
                                <span>Συνολικός Χρόνος:</span>
                                <strong>{routeData.total_duration} λεπτά</strong>
                            </div>
                            <div className="result-item">
                                <span>Συνολική Απόσταση:</span>
                                <strong>{routeData.total_distance.toFixed(2)} km</strong>
                            </div>
                            <div className="result-item">
                                <span>Προτεινόμενη Αναχώρηση:</span>
                                <strong>{new Date(routeData.suggested_departure_time).toLocaleTimeString('el-GR')}</strong>
                            </div>
                            {lastUpdate && (
                                <div className="result-item">
                                    <span>Τελευταία Ενημέρωση:</span>
                                    <strong>{lastUpdate.toLocaleTimeString('el-GR')}</strong>
                                </div>
                            )}
                            {realTimeMode && (
                                <div className="live-indicator">
                                    <span className="pulse"></span> LIVE
                                </div>
                            )}
                        </div>
                    )}
                </div>

                <div className="map-container">
                    <LoadScript googleMapsApiKey={GOOGLE_MAPS_API_KEY}>
                        <GoogleMap
                            mapContainerStyle={mapContainerStyle}
                            center={center}
                            zoom={12}
                        >
                            {/* Start Marker */}
                            <Marker
                                position={{ lat: startLocation.lat, lng: startLocation.lng }}
                                label="S"
                                icon={{
                                    url: 'http://maps.google.com/mapfiles/ms/icons/green-dot.png'
                                }}
                            />

                            {/* Destination Markers */}
                            {routeData?.waypoints.slice(1).map((waypoint, index) => (
                                <Marker
                                    key={index}
                                    position={{ lat: waypoint.lat, lng: waypoint.lng }}
                                    label={`${index + 1}`}
                                    icon={{
                                        url: 'http://maps.google.com/mapfiles/ms/icons/red-dot.png'
                                    }}
                                />
                            ))}

                            {/* Route Polylines */}
                            {routeData?.routes.map((route, index) => (
                                <Polyline
                                    key={index}
                                    path={google.maps.geometry.encoding.decodePath(route.polyline)}
                                    options={{
                                        strokeColor: '#2196F3',
                                        strokeOpacity: 0.8,
                                        strokeWeight: 4
                                    }}
                                />
                            ))}
                        </GoogleMap>
                    </LoadScript>
                </div>
            </div>
        </div>
    );
}

export default App;