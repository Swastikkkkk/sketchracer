// the circuit of the day, and the next one at midnight
import { useEffect, useState } from 'react'; import { daily, dayOf } from '../game/daily.js';
export function useDaily() { const [day, setDay] = useState(dayOf), [ev, set] = useState(); useEffect(() => { const t = setInterval(() => setDay(dayOf()), 5000); return () => clearInterval(t); }, []); useEffect(() => { let on = 1; daily(day).then((e) => on && set(e), () => on && set(null)); return () => { on = 0; }; }, [day]); return ev; }
