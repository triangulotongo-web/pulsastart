"""Localise user-facing JavaScript without changing storage keys or identifiers."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
MAPPING={
 'Fotografía del tanque que hay que adivinar':'Photograph of the tank to identify',
 'Fotografía del ':'Photograph of ',
 '>Dato<':'>Specification<',
 'Datos de las fichas de la enciclopedia. Pulsa en la foto o el nombre de cada tanque para leer su historia completa.':'Data from the vehicle profiles. Select a photograph or vehicle name to read the full profile and its sources.',
 "'es-ES'":"'en-GB'",
 'Retos jugados':'Rounds played','Aciertos':'Correct answers','Racha actual':'Current streak','Mejor racha':'Best streak',
 'Reto del día':'Daily challenge','Práctica libre':'Practice round','Pista:':'Hint:',
 '¡Correcto!':'Correct!','No era ese.':'Not this time.','Era el ':'The answer was ',
 'Mañana habrá un tanque nuevo.':'A new tank arrives tomorrow.',
 '${esc(t.tipo.toLowerCase())} de ${esc(t.nacion)}':'${esc(t.tipo.toLowerCase())} from ${esc(t.nacion)}',
 "' tanques'":"' tanks'", "' tanque'":"' tank'",
 'No hay tanques con esos filtros.':'No tanks match these filters.',
}
def apply():
    for p in list(ROOT.glob('herramientas/*.js')) + [ROOT/'index.html']:
        s=p.read_text('utf-8')
        for a,b in MAPPING.items(): s=s.replace(a,b)
        p.write_text(s,encoding='utf-8')
if __name__=='__main__': apply()
