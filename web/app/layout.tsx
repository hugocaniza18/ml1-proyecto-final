import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = { title:'Roya de soja | FIUNA', description:'Resultados finales E7 de la evaluación meteorológica retrospectiva de la roya de soja. Machine Learning 1, FIUNA.' };
export default function Layout({children}:{children:React.ReactNode}) {return <html lang="es"><body>{children}</body></html>}
