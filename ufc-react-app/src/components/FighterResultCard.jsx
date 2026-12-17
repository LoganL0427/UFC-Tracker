function FighterResultCard({ result }) {
    const fighter = result

    if (fighter.does_not_exist) {
        return <p>{fighter.does_not_exist}</p>
    }

    return(
        <div className="result-card">
            {fighter.uncertainty && (
                <p className="uncertainty-popup">
                    Interpreted your search as <strong>{fighter.uncertainty}</strong>.
                </p>
            )}

            <h1>{fighter.fighter_name}</h1>

            {fighter.nickname && <p className="nickname">{fighter.nickname}</p>}

            {fighter.photo_url && <a href={fighter.photo_url} target='_blank' rel='noreferrer'>View Photo</a>}

            <div className="info-grid">
                <div>
                    <strong>Record: {fighter.record || "Not Found"}</strong>
                </div>
                <div>
                    <strong>Wins By Knockout: {fighter.wins_by_ko || "Not Found"}</strong>
                </div>
                <div>
                    <strong>Wins By Submission: {fighter.wins_by_sub || "Not Found"}</strong>
                </div>
                <div>
                    <strong>Wins By Decision: {fighter.wins_by_dec || "Not Found"}</strong>
                </div>
                <div>
                    <strong>Weight Class: {fighter.weightclass || "Not Found"}</strong>
                </div>
                <div>
                    <strong>Height: {fighter.height || "Not Found"}</strong>
                </div>
                <div>
                    <strong>Reach: {fighter.reach || "Not Found"}</strong>
                </div>
                <div>
                    <strong>Stance: {fighter.stance || "Not Found"}</strong>
                </div>
                <div>
                    <strong>Nationality: {fighter.nationality || "Not Found"}</strong>
                </div>
            </div>

            {fighter.next_fight_date && 
            <p>
                <strong>Next Fight On {fighter.next_fight_date} Against {fighter.next_opponent}</strong>
            </p>
            }
            
        </div>
    )
}

export default FighterResultCard;
