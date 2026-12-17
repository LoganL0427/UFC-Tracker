import { useState, useEffect } from 'react';
import axios from 'axios';
import FighterResultCard from './components/FighterResultCard';
import FighterSearchForm from './components/FighterSearchForm';
import './App.css';

function App() {

  const [fighterName, setFighterName] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)
  const [searchHistory, setSearchHistory] = useState(() => {
    const saved = localStorage.getItem('searchHistory')
    return saved ? JSON.parse(saved) : []
  })

  useEffect(() => {
    localStorage.setItem('searchHistory', JSON.stringify(searchHistory))
  }, [searchHistory])

  const handleSearch = async (name) => {

    setLoading(true);
    setError(null);
    setResult(null);

    try {

      console.log("Sending request to the backend with name: ", name.trim());

      const response = await axios.post('http://localhost:3000/get_fighter', {

        name: name.trim()

      });

      console.log("Backend response status: ", response.status);
      console.log("Backend response data: ", response.data);

      const countMissing = (fighter) => {
        return Object.values(fighter).filter(
          value => value === null || value === "Not Found"
        ).length;
      };

      setSearchHistory(prev => {
        const existing = prev.find(
          fighter => fighter.fighter_name === response.data.fighter_name
        );

        const bestResult =
          existing && countMissing(response.data) > countMissing(existing)
            ? existing
            : response.data;

        setResult(bestResult);

        const filtered = prev.filter(
          fighter => fighter.fighter_name !== response.data.fighter_name
        );

        return [bestResult, ...filtered];
      });

    } catch (err) {

      console.error("Axios error object: ", err);
      console.error("Error response error (if any): ", err.response);
      console.error("Error request details: ", err.request);
      console.error("Error message: ", err.message);

      setError(err.response?.data?.error || "Failed to fetch fighter data. Is the backend running on port 3000?");

    } finally {
      setLoading(false);
    }

  };

  return (
    <div className="app-container">
      <h1>Welcome To Your Fighter Search Engine!</h1>

      <FighterSearchForm
        fighterName={fighterName}
        setFighterName={setFighterName}
        loading={loading}
        error={error}
        onSearch={handleSearch}
        searchHistory={searchHistory}
        setResult={setResult}
      />

      {result && <FighterResultCard result={result} />}

    </div>
  )

}

export default App
