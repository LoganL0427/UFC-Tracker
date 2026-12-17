import {useState} from 'react'

function FighterSearchForm({
    fighterName,
    setFighterName,
    loading,
    error,
    onSearch,
    searchHistory,
    setResult
}) {

    const [showHistory, setShowHistory] = useState(false)

    const handleSubmit = (e) => {
        e.preventDefault();

        if (fighterName.trim()) {
            onSearch(fighterName);
        }
    }

    return <div>

        {searchHistory.length > 0 && (
            <div className="search-history">
                <button onClick={() => setShowHistory(!showHistory)}>
                    Recent Searches
                </button>
                {showHistory && (
                    <div className="history-dropdown">
                        {searchHistory.map((name, index) => (
                            <button key={index} onClick={() => {
                                setResult(name)
                                setShowHistory(false)
                                setFighterName('')
                            }}>
                                {name.fighter_name}
                            </button>
                        ))}
                    </div>
                )}
            </div>
            )}

        <form onSubmit={handleSubmit} className="submit-form">
            <input
                type='text'
                value={fighterName}
                onChange={(e) => setFighterName(e.target.value)}
                placeholder="Enter a fighter's name (e.g. Conor Mcgregor)"
                disabled={loading}
            />
            <button
            type='submit'
            disabled={loading}
            className='search-button'
            >
                {loading ? 'Searching...': 'Search!'}
            </button>
        </form>
        {loading && (
        <div className="loading-container">
            <div className="hourglass">⏳</div>
            <p className="loading-text">Fetching fighter data<span className="dots"></span></p>
        </div>
        )}
        {error && <p className="error-msg">{error}</p>}
            </div>
}

export default FighterSearchForm;