"""Fictional coordination packages for four tabletop exhibit design exercises."""
import json
from cad_networks import _solve, _table


PACKAGES = [
    ("Cooling loop training gallery", "water_loop", ("supply", "return"), "Gallery layout",
     "The trainer gained a hinged access cover. The shop asked whether the proposed low-drag clips can be used.",
     "The access cover was accepted. Purchasing has no acceptance stamp for the substitute clips. The instructor requested the existing turn allowance be kept.",
     (1, 0, 0)),
    ("Catchment demonstration island", "gravity_channel", ("upland", "basin"), "Island layout",
     "The mock basin moved during the walkthrough. The vendor also offered a different groove pack and the educator proposed a shorter demonstration.",
     "The basin location and the educator’s revised run sheet passed the walkthrough. The new groove pack is waiting for a sample and cannot go into this build.",
     (1, 1, 0)),
    ("Two-probe interpretive wall", "sensor_duct", ("light", "humidity"), "Wall layout",
     "A label recess intersects the marked channels. The supplier submitted revised clip charges. Teaching staff circulated alternate sensor assignments.",
     "We accepted the recessed label and the replacement clip schedule. Teaching staff withdrew the alternate assignments after the exhibit script was printed.",
     (1, 0, 1)),
    ("Interactive rain-table annex", "gravity_channel", ("roof", "court"), "Annex layout",
     "A viewing insert moved after assembly. The revised tray quotation and the revised worksheet both went through the annex review.",
     "All three annex attachments cleared review. The separate touring-display discussion is outside this transmittal and its alternate pack is still on hold.",
     (1, 1, 1)),
]

BRIEF = """Design both tabletop exhibit runs in worksheet order. All quantities and prices are fictional exercise units. Read the correspondence, minutes and signed transmittals to establish the governing record set. Cite the transmittal filename as release and cite one attachment filename each for plan, method and catalog. Issuing a drawing does not automatically replace the other records. Later discussion may concern other work or a pending proposal.
Only scheduled segments connect marked nodes. A forward segment admits travel from a to b only. A both segment admits either direction. Each route must be simple, use at most max_edges, and satisfy its assigned start and end. A closed fixture rectangle blocks any segment touching it. Shared nodes are allowed. Combined load on a physical segment must fit its capacity, including opposite directions. Effort for a run equals its load times (sum of segment length times drag plus turn_effort times bends). Enforce each max_effort. Each axis change is one bend. Pay rate times length plus bend_fee times bends for each run, plus installation once per distinct used segment. Minimize total installed cost, breaking ties alphabetically by complete option string.
Join visited node IDs with hyphens per route and separate routes with a slash. Draw each tagged route through all nodes (also intermediate collinear points), along with all issued rectangles. The axes increase right and up. Explain the selected release and the capacity and cost tradeoffs.
Metrics (exact keys): total_length total_bends first_effort second_effort shared_edges installed_cost.
"""


def solve_from_intake(case_id, public_files, intake):
    if set(intake) != {"release", "plan", "method", "catalog"} or not all(
            isinstance(value, str) and value in public_files for value in intake.values()):
        raise ValueError("Select one available filename for each record.")
    first_line = public_files[intake["release"]].splitlines()[0].split(" | ")
    if len(first_line) != 3 or first_line[:2] != ["Tabletop transmittal", case_id]:
        raise ValueError("Select a transmittal for this project.")
    release = dict(release=intake["release"], revision=first_line[2],
                   sources={k: intake[k] for k in ("plan", "method", "catalog")})
    attachments = {intake[k]: public_files[intake[k]] for k in ("plan", "method", "catalog")}
    try:
        return _solve({**attachments, "release.json": json.dumps(release)})
    except (TypeError, IndexError) as exc:
        raise ValueError("Selected attachments have no feasible paired design.") from exc


def _build(i, spec):
    title, family, tags, discipline, question, disposition, approved = spec
    ident = f"coord-{i+1:02d}"
    code = ("GL", "CI", "IW", "RA")[i]
    names = [(f"{code}-D{n}.csv", f"{code}-W{n}.json", f"{code}-S{n}.csv") for n in (17, 23, 28)]
    roles = ("plan", "method", "catalog")
    def nid(c, r):
        return "ABCDEF"[c] + str(r)
    def coord(c, r):
        return ([1, 4, 8+i, 13+i, 18+i, 23+i][c], [1, 5+i, 10+i, 16+i][r])
    def documents(v):
        rows = [["node", nid(c,r), *coord(c,r), "", "", "", ""] for c in range(6) for r in range(4)]
        c, r = ((1, 0), (3, (2+i)%4), (0, 3))[v]
        p, q = coord(c,r), coord(c+1,r)
        x, y = (p[0]+q[0])/2, p[1]
        rows.append(["keepout", "access-insert", "", "", x-.25, y-.5, x+.25, y+.5])
        edges = []
        for c in range(6):
            for r in range(4):
                neighbors = []
                if c < 5:
                    neighbors.append((c+1,r,"forward"))
                if r < 3 and (c,r) != ((i+2)%5,1):
                    neighbors.append((c,r+1,"both"))
                for cc,rr,direction in neighbors:
                    k = len(edges)+1
                    edges.append([f"L{k:02d}", nid(c,r),nid(cc,rr),direction,
                                  4 if (k+2*i+v)%5<2 else 6,1+(3*k+i+v)%4,
                                  9+(17*k*k+7*k*i+13*v*k)%91])
        runs = [dict(tag=tag,start=nid(0,(i+2*j)%4),end=nid(5,(i+1+2*j+v*j)%4),
                     load=2+j, max_effort=355+125*j,rate=2+j,bend_fee=6+2*j) for j,tag in enumerate(tags)]
        return [_table(["kind","tag","x","y","xmin","ymin","xmax","ymax"],rows),
                json.dumps(dict(turn_effort=3+v,max_edges=10,runs=runs),indent=2),
                _table(["id","a","b","direction","capacity","drag","installation"],edges)]
    release1, release2, draft = [f"{code}-T{n}.txt" for n in (31,46,52)]
    def trans(revision, body):
        return f"Tabletop transmittal | {ident} | {revision}\n{body}\n"
    base = dict(zip(names[0], documents(0)))
    base.update({"brief.txt":title+"\n"+BRIEF,release1:trans("R1",
        f"Signed by J. Lin, exhibit coordinator. Issue for tabletop layout. Attachment register: {', '.join(names[0])}.")})
    revised = dict(zip(names[1],documents(1)))
    revised.update(dict(zip(names[2],documents(2))))
    revised.update({
        release2:trans("R2",f"Approved / J. Lin. Implement the accepted portions of coordination minute {code}-M4. All earlier approvals stand outside that scope. Refer to the clerk's attachment index."),
        draft:trans("R2","DRAFT for touring configuration. Distribution for comment only. Signature pending."),
        "mail-thread.txt":f"From: bench lead\nTo: exhibit coordinator\n{question}\n\nFrom: production clerk\nFor the touring variant I have queued a further drawing, worksheet and supply schedule. Can I release them too?\n\nFrom: exhibit coordinator\nNo. Those are review copies only. The signed disposition covers the fixed installation.",
        "coordination-minute.txt":f"{code}-M4 | Fixed installation | Approved minutes\n{disposition}\n",
        "attachment-index.txt":"Clerk's index, by submission (indexing does not authorize use).\n"+
            "\n".join(f"{stage}: {discipline} {a}, teaching worksheet {b}, vendor schedule {c}." for stage,(a,b,c) in zip(("Original shop issue","Walkthrough package","Touring review copies"),names))})
    def selection(rel, versions):
        return {"release":rel, **{k:names[v][j] for j,(k,v) in enumerate(zip(roles,versions))}}
    return dict(id=ident,title=title,family=family,plan_unit="cm",bounds=[0,0,28,21],
                initial_files=base,revision_files=revised,
                initial=solve_from_intake(ident,base,selection(release1,(0,0,0))),
                revised=solve_from_intake(ident,{**base,**revised},selection(release2,approved)))


def build_professional_cases():
    return [_build(i,spec) for i,spec in enumerate(PACKAGES)]
