"""Match school names in admissions_pre2011.csv (Wayback pull of ABA-LSAC Official Guide) to panel keys.
Usage: python3 match_pre2011.py <admissions_pre2011.csv>  -> data/admissions_pre2011.csv (with `school`)."""
import pandas as pd, re, sys, os, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
B = os.path.join(os.path.dirname(__file__), '..', 'data')
src = open(os.path.join(os.path.dirname(__file__), 'build_admissions.py')).read()
ns = {'re': re, 'os': os}
exec(src[src.index('src = open'):src.index('def num')].replace("os.path.join(os.path.dirname(__file__), 'canon.py')", repr(os.path.join(os.path.dirname(__file__), 'canon.py'))), ns)
canon = ns['canon']

d = pd.read_csv(sys.argv[1])
targets = sorted(pd.read_csv(f'{B}/admissions.csv').school.unique())
STOP = set('university of the school law college center at and in s'.split())
def toks(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = s.replace('&', ' and ').replace("'", '')
    return [t for t in re.split(r'[^a-z0-9]+', s) if t and t not in STOP]

MANUAL = {  # raw (as printed) -> panel key
 'University of Washington School of Law': 'WASHINGTON, UNIVERSITY OF', 'WASHINGTON, UNIVERSITY OF': 'WASHINGTON, UNIVERSITY OF',
 'WASHINGTON UNIVERSITY': 'WASHINGTON UNIVERSITY', 'Washington University in St. Louis School of Law': 'WASHINGTON UNIVERSITY',
 'Washington University School of Law': 'WASHINGTON UNIVERSITY',
 'Harvard Law School': 'HARVARD UNIVERSITY', 'HARVARD LAW SCHOOL': 'HARVARD UNIVERSITY', 'Harvard University Law School': 'HARVARD UNIVERSITY',
 'Yale Law School': 'YALE UNIVERSITY', 'Cornell Law School': 'CORNELL UNIVERSITY', 'Notre Dame Law School': 'NOTRE DAME, UNIVERSITY OF',
 'Tulane University Law School': 'TULANE UNIVERSITY', 'University of Missouri School of Law': 'MISSOURI, UNIVERSITY OF',
 'University of Missouri—Kansas City School of Law': 'MISSOURI-KANSAS CITY, UNIVERSITY OF',
 'University of Arkansas School of Law': 'ARKANSAS, FAYETTEVILLE, UNIVERSITY OF', 'UNIVERSITY OF ARKANSAS SCHOOL OF LAW': 'ARKANSAS, FAYETTEVILLE, UNIVERSITY OF',
 'University of Arkansas at Little Rock, William H. Bowen School of Law': 'ARKANSAS, LITTLE ROCK, UNIVERSITY OF',
 'University of Texas School of Law': 'TEXAS AT AUSTIN, UNIVERSITY OF', 'The University of Texas School of Law': 'TEXAS AT AUSTIN, UNIVERSITY OF',
 'University of Southern California Law School': 'SOUTHERN CALIFORNIA, UNIVERSITY OF',
 'University of Southern California, Gould School of Law': 'SOUTHERN CALIFORNIA, UNIVERSITY OF',
 'UNIVERSITY OF SOUTHERN CALIFORNIA, GOULD SCHOOL OF LAW': 'SOUTHERN CALIFORNIA, UNIVERSITY OF',
 'Southern Illinois University School of Law': 'SOUTHERN ILLINOIS UNIVERSITY-CARBONDALE',
 'Southern University Law Center': 'SOUTHERN UNIVERSITY', 'SOUTHERN UNIVERSITY LAW CENTER': 'SOUTHERN UNIVERSITY',
 'Southwestern Law School': 'SOUTHWESTERN LAW SCHOOL', 'Southwestern University School of Law': 'SOUTHWESTERN LAW SCHOOL', 'SOUTHWESTERN UNIVERSITY': 'SOUTHWESTERN LAW SCHOOL',
 'SMU Dedman School of Law': 'SOUTHERN METHODIST UNIVERSITY', 'Louis D. Brandeis School of Law at the University of Louisville': 'LOUISVILLE, UNIVERSITY OF',
 'University of Louisville’s Brandeis School of Law': 'LOUISVILLE, UNIVERSITY OF',
 'Benjamin N. Cardozo School of Law, Yeshiva University': 'CARDOZO SCHOOL OF LAW',
 'University at Buffalo Law School, The State University of New York (SUNY)': 'UNIVERSITY OF BUFFALO-SUNY',
 'STATE UNIVERSITY OF NEW YORK AT BUFFALO': 'UNIVERSITY OF BUFFALO-SUNY',
 'Chicago-Kent College of Law, Illinois Institute of Technology': 'CHICAGO-KENT COLLEGE OF LAW-IIT', 'ILLINOIS INSTITUTE OF TECHNOLOGY': 'CHICAGO-KENT COLLEGE OF LAW-IIT',
 'Rutgers University School of Law—Newark': 'RUTGERS UNIVERSITY', 'Rutgers—The State University of New Jersey—School of Law—Camden': 'RUTGERS UNIVERSITY',
 'DICKINSON SCHOOL OF LAW': 'PENN STATE (ALL CAMPUSES)', 'Penn State University, The Dickinson School of Law': 'PENN STATE (ALL CAMPUSES)',
 'HAMLINE UNIVERSITY': 'MITCHELL|HAMLINE', 'Hamline University School of Law': 'MITCHELL|HAMLINE',
 'WILLIAM MITCHELL COLLEGE OF LAW': 'MITCHELL|HAMLINE', 'William Mitchell College of Law': 'MITCHELL|HAMLINE',
 'JOHN MARSHALL LAW SCHOOL': 'UNIVERSITY OF ILLINOIS CHICAGO SCHOOL OF LAW', 'The John Marshall Law School': 'UNIVERSITY OF ILLINOIS CHICAGO SCHOOL OF LAW',
 'JOHN MARSHALL LAW SCHOOL - ATLANTA': "ATLANTA'S JOHN MARSHALL LAW SCHOOL", 'Atlanta’s John Marshall Law School': "ATLANTA'S JOHN MARSHALL LAW SCHOOL",
 'DWAYNE O. ANDREAS SCHOOL OF LAW': 'BARRY UNIVERSITY', 'Barry University Dwayne O. Andreas School of Law': 'BARRY UNIVERSITY',
 'FRANKLIN PIERCE LAW CENTER': 'NEW HAMPSHIRE UNIVERSITY OF', 'Franklin Pierce Law Center': 'NEW HAMPSHIRE UNIVERSITY OF',
 'UNIVERSITY OF NEW HAMPSHIRE SCHOOL OF LAW': 'NEW HAMPSHIRE UNIVERSITY OF',
 'NEW ENGLAND SCHOOL OF LAW': 'NEW ENGLAND LAW | BOSTON', 'New England Law | Boston': 'NEW ENGLAND LAW | BOSTON',
 'Phoenix School of Law': 'ARIZONA SUMMIT LAW SCHOOL', 'QUINNIPIAC COLLEGE': 'QUINNIPIAC UNIVERSITY',
 'MCGEORGE SCHOOL OF LAW': 'MCGEORGE SCHOOL OF LAW', 'UNIVERSITY OF THE PACIFIC, MCGEORGE SCHOOL OF LAW': 'MCGEORGE SCHOOL OF LAW',
 'University of the Pacific, McGeorge School of Law': 'MCGEORGE SCHOOL OF LAW',
 'Lewis & Clark Law School': 'LEWIS AND CLARK COLLEGE', 'Michigan State University College of Law': 'MICHIGAN STATE UNIVERSITY',
 'MICHIGAN STATE UNIVERSITY - DCL College': 'MICHIGAN STATE UNIVERSITY', 'Michigan State University—DCL College of Law': 'MICHIGAN STATE UNIVERSITY',
 'University of St. Thomas School of Law—Minneapolis': 'ST. THOMAS, UNIVERSITY OF (MINNESOTA)', 'UNIVERSITY OF ST. THOMAS SCHOOL OF LAW': 'ST. THOMAS, UNIVERSITY OF (MINNESOTA)',
 'ST. THOMAS UNIVERSITY': 'ST. THOMAS UNIVERSITY (FLORIDA)', 'St. Thomas University School of Law': 'ST. THOMAS UNIVERSITY (FLORIDA)',
 'City University of New York School of Law at Queens College': 'CITY UNIVERSITY OF NEW YORK',
 'University of The District of Columbia—The David A. Clarke School of Law': 'DISTRICT OF COLUMBIA',
 'University of the District of Columbia—David A. Clarke School of Law': 'DISTRICT OF COLUMBIA',
 'Texas Southern University—Thurgood Marshall School of Law': 'TEXAS SOUTHERN UNIVERSITY',
 'University of Nevada, Las Vegas, William S. Boyd School of Law': 'UNIVERSITY OF NEVADA - LAS VEGAS',
 'Inter American University School of Law': 'INTER AMERICAN UNIVERSITY OF PUERTO RICO',
 'Pontifical Catholic University of Puerto Rico, School of Law': 'PONTIFICAL CATHOLIC UNIVERSITY OF P.R.',
 'Widener University School of Law': 'WIDENER UNIVERSITY-DELAWARE', 'WIDENER UNIVERSITY': 'WIDENER UNIVERSITY-DELAWARE',
 'Indiana University School of Law—Indianapolis': 'INDIANA UNIVERSITY - INDIANAPOLIS',
 'Indiana University School of Law—Bloomington': 'INDIANA UNIVERSITY - BLOOMINGTON', 'Indiana University Maurer School of Law—Bloomington': 'INDIANA UNIVERSITY - BLOOMINGTON',
 'INDIANA UNIVERSITY MAURER SCHOOL OF LAW—BLOOMINGTON': 'INDIANA UNIVERSITY - BLOOMINGTON',
 'Western New England College School of Law': 'WESTERN NEW ENGLAND UNIVERSITY', 'WESTERN NEW ENGLAND COLLEGE': 'WESTERN NEW ENGLAND UNIVERSITY',
 'Western State University College of Law': 'WESTERN STATE COLLEGE OF LAW', 'WESTERN STATE UNIVERSITY': 'WESTERN STATE COLLEGE OF LAW',
 'Thomas M. Cooley Law School': 'THOMAS M. COOLEY LAW SCHOOL', 'The Thomas M. Cooley Law School': 'THOMAS M. COOLEY LAW SCHOOL', 'THE THOMAS M. COOLEY LAW SCHOOL': 'THOMAS M. COOLEY LAW SCHOOL',
 'Cleveland State University—Cleveland-Marshall College of Law': 'CLEVELAND STATE UNIVERSITY',
 'William & Mary Law School': 'WILLIAM AND MARY LAW SCHOOL', 'College of William & Mary—Marshall-Wythe School of Law': 'WILLIAM AND MARY LAW SCHOOL',
 'COLLEGE OF WILLIAM AND MARY': 'WILLIAM AND MARY LAW SCHOOL', 'WILLIAM AND MARY, COLLEGE OF': 'WILLIAM AND MARY LAW SCHOOL',
 'Touro College—Jacob D. Fuchsberg Law Center': 'TOURO COLLEGE', 'Pace University School of Law': 'PACE UNIVERSITY',
 'University of Utah S.J. Quinney College of Law': 'UTAH, UNIVERSITY OF', 'UNIVERSITY OF UTAH S.J. QUINNEY COLLEGE OF LAW': 'UTAH, UNIVERSITY OF',
 'Ave Maria School of Law': 'AVE MARIA SCHOOL OF LAW', 'AVE MARIA UNIVERSITY SCHOOL OF LAW': 'AVE MARIA SCHOOL OF LAW',
 'American University, Washington College of Law': 'AMERICAN UNIVERSITY', 'BOSTON UNIVERSITY SCHOOL OF LAW': 'BOSTON UNIVERSITY',
 'Boston College Law School': 'BOSTON COLLEGE', 'Boston University School of Law': 'BOSTON UNIVERSITY',
 'MISSOURI-COLUMBIA, UNIVERSITY OF': 'MISSOURI, UNIVERSITY OF', 'Mississippi College School of Law': 'MISSISSIPPI COLLEGE',
 'The University of Mississippi School of Law': 'MISSISSIPPI, UNIVERSITY OF', 'New York University School of Law': 'NEW YORK UNIVERSITY',
 'ST. LOUIS UNIVERSITY': 'SAINT LOUIS UNIVERSITY', 'University of San Diego—School of Law': 'SAN DIEGO, UNIVERSITY OF',
 'THE UNIVERSITY OF MEMPHIS—CECIL C. HUMPHREYS SCHOOL OF LAW': 'MEMPHIS, UNIVERSITY OF', 'The University of Memphis—Cecil C. Humphreys School of Law': 'MEMPHIS, UNIVERSITY OF',
 'WILLIAM S. BOYD SCHOOL OF LAW': 'UNIVERSITY OF NEVADA - LAS VEGAS', 'YESHIVA UNIVERSITY': 'CARDOZO SCHOOL OF LAW',
 'WIDENER UNIVERSITY SCHOOL OF LAW': 'WIDENER UNIVERSITY-DELAWARE', 'Widener University School of Law—Delaware': 'WIDENER UNIVERSITY-DELAWARE',
 'WIDENER UNIVERSITY-HARRISBURG': 'WIDENER-COMMONWEALTH',
 'LOYOLA LAW SCHOOL, LOYOLA MARYMOUNT UNIVERSITY': 'LOYOLA MARYMOUNT UNIVERSITY-LOS ANGELES', 'Loyola Law School, Loyola Marymount University': 'LOYOLA MARYMOUNT UNIVERSITY-LOS ANGELES',
 'SOUTH TEXAS COLLEGE OF LAW': 'SOUTH TEXAS COLLEGE OF LAW HOUSTON', 'South Texas College of Law': 'SOUTH TEXAS COLLEGE OF LAW HOUSTON',
 'TEXAS WESLEYAN UNIVERSITY': 'TEXAS A&M UNIVERSITY', 'Texas Wesleyan University School of Law': 'TEXAS A&M UNIVERSITY',
}
cores = {t: set(toks(t)) for t in targets}
def match(raw):
    if raw in MANUAL: return MANUAL[raw], 'manual'
    c = canon(raw)
    if c in cores: return c, 'canon'
    rt = set(toks(raw))
    cand = [t for t, k in cores.items() if k and k <= rt]
    if cand:
        best = max(cand, key=lambda t: len(cores[t]))
        tie = [t for t in cand if len(cores[t]) == len(cores[best])]
        return (best, 'subset') if len(tie) == 1 else (None, 'ambiguous:' + '|'.join(tie))
    return None, 'none'

m = {r: match(r) for r in d.school_raw.unique()}
d['school'] = d.school_raw.map(lambda r: m[r][0]); d['match'] = d.school_raw.map(lambda r: m[r][1])
bad = {r: v for r, v in m.items() if v[0] is None}
print('unmatched:', len(bad)); [print(' ', r, '->', v[1]) for r, v in sorted(bad.items())]
print('subset matches:'); [print(' ', r, '->', v[0]) for r, v in sorted(m.items()) if v[1] == 'subset']
# merged entities (Rutgers, Penn State, Mitchell|Hamline): one row per school-year, sum counts, matric-weighted pcts
d = d[d.school.notna()]
d.to_csv(f'{B}/admissions_pre2011_raw_matched.csv', index=False)
