// src/App.tsx
import Auth from './Auth';
import { useEffect, useState } from 'react';

interface Driver {
  id: number;
  first_name: string;
  last_name: string;
  license_number: string;
  phone: string;
}

interface Vehicle {
  id: number;
  plate_number: string;
  brand: string;
  model: string;
  year: number;
  vehicle_type: string;
  status: string;
  driver: Driver | null;
  last_lat: number | null;
  last_lon: number | null;
  last_update: string | null;
}

function App() {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isLoggedIn, setIsLoggedIn] = useState<boolean>(false);

  // Функция для безопасного выполнения fetch с refresh-токеном
  const fetchWithRefresh = async (url: string, options?: RequestInit): Promise<Response> => {
    const token = localStorage.getItem('accessToken');
    const refresh = localStorage.getItem('refreshToken');

    let response = await fetch(url, {
      ...options,
      headers: {
        'Authorization': token ? `Bearer ${token}` : '',
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (response.status === 401 && refresh) {
      console.log('Access token expired. Trying to refresh...');

      const refreshRes = await fetch('http://localhost:8000/api/token/refresh/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh }),
      });

      if (refreshRes.ok) {
        const data = await refreshRes.json();
        localStorage.setItem('accessToken', data.access);
        
        // Повторяем запрос с новым токеном
        return fetch(url, {
          ...options,
          headers: {
            'Authorization': `Bearer ${data.access}`,
            'Content-Type': 'application/json',
            ...options?.headers,
          },
        });
      } else {
        // Refresh не прошёл — очищаем токены
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        throw new Error('Session expired');
      }
    }

    return response;
  };

  const loadVehicles = async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await fetchWithRefresh('http://localhost:8000/api/vehicles/');
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data: Vehicle[] = await response.json();
      setVehicles(data);
    } catch (err: any) {
      console.error('Failed to load vehicles:', err);
      setError(err.message || 'Неизвестная ошибка');
    } finally {
      setLoading(false);
    }
  };

  const handleLoginSuccess = () => {
    setIsLoggedIn(true);
    loadVehicles();
  };

  const handleLogout = () => {
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    setIsLoggedIn(false);
    setVehicles([]);
  };

  useEffect(() => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      setIsLoggedIn(true);
      loadVehicles();
    }
  }, []);

  return (
    <div className="App" style={{ padding: '20px', fontFamily: 'Arial, sans-serif', backgroundColor: '#f5f5f5' }}>
      {!isLoggedIn ? (
        <Auth onLoginSuccess={handleLoginSuccess} />
      ) : (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '20px' }}>
            <h1 style={{ color: '#333', margin: 0 }}>Транспортные средства</h1>
            <button
              onClick={handleLogout}
              style={{
                padding: '8px 16px',
                backgroundColor: '#e74c3c',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Выйти
            </button>
          </div>

          {error && (
            <div style={{ color: 'red', marginBottom: '10px', padding: '10px', backgroundColor: '#ffe6e6', borderRadius: '4px' }}>
              Ошибка: {error}
            </div>
          )}

          {loading ? (
            <p style={{ color: '#666', fontSize: '18px' }}>Загрузка данных...</p>
          ) : (
            <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
              {vehicles.length === 0 ? (
                <li style={{ padding: '15px', border: '1px solid #ddd', borderRadius: '4px', backgroundColor: '#fff' }}>
                  Нет доступных машин
                </li>
              ) : (
                vehicles.map((v) => (
                  <li 
                    key={v.id} 
                    style={{ 
                      border: '1px solid #ddd', 
                      margin: '8px 0', 
                      padding: '15px', 
                      borderRadius: '4px',
                      backgroundColor: '#fff',
                      boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
                      transition: 'box-shadow 0.2s'
                    }}
                    onMouseEnter={(e) => e.currentTarget.style.boxShadow = '0 4px 8px rgba(0,0,0,0.15)'}
                    onMouseLeave={(e) => e.currentTarget.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)'}
                  >
                    <h3 style={{ margin: '0 0 5px 0', color: '#2c3e50' }}>
                      {v.brand} {v.model} ({v.plate_number})
                    </h3>
                    <p style={{ margin: '5px 0', color: '#7f8c8d' }}>
                      <strong>Статус:</strong> {v.status}
                    </p>
                    <p style={{ margin: '5px 0', color: '#7f8c8d' }}>
                      <strong>Год выпуска:</strong> {v.year}
                    </p>
                    {v.driver ? (
                      <p style={{ margin: '5px 0', color: '#27ae60' }}>
                        <strong>Водитель:</strong> {v.driver.first_name} {v.driver.last_name} ({v.driver.license_number})
                      </p>
                    ) : (
                      <p style={{ margin: '5px 0', color: '#e74c3c' }}>
                        <strong>Водитель:</strong> не назначен
                      </p>
                    )}
                    {v.last_lat && v.last_lon && (
                      <p style={{ margin: '5px 0', color: '#9b59b6' }}>
                        <strong>Последние координаты:</strong> {v.last_lat}, {v.last_lon}
                      </p>
                    )}
                  </li>
                ))
              )}
            </ul>
          )}
        </>
      )}
    </div>
  );
}

export default App;
