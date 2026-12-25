"""Regenerate the small hand-written demonstration set in data/."""
import json
from pathlib import Path

L, T, M = {"L": 1}, {"T": 1}, {"M": 1}
ENERGY = {"M": 1, "L": 2, "T": -2}
items = [
    dict(id="heat_mode", question="Rod with ends at zero, initial profile U sin(pi x/L), diffusivity D. Find u(x,t).",
         reference="U*sin(pi*x/L)*exp(-D*pi^2*t/L^2)",
         symbols=dict(U="positive", x="positive", L="positive", D="positive", t="positive"),
         dims=dict(U={"K": 1}, x=L, L=L, t=T, D={"L": 2, "T": -1}), answer_dims={"K": 1},
         governing="diff(u,t)-D*diff(u,x,2)",
         conditions=[dict(at=dict(x="0"), equals="0"), dict(at=dict(x="L"), equals="0"),
                     dict(at=dict(t="0"), equals="U*sin(pi*x/L)")]),
    dict(id="well_energy", question="Energy levels of a particle of mass m in an infinite well of width a (h is the reduced Planck constant).",
         reference="n^2*pi^2*h^2/(2*m*a^2)",
         symbols=dict(n="integer", h="positive", m="positive", a="positive"),
         dims=dict(h={"M": 1, "L": 2, "T": -1}, m=M, a=L), answer_dims=ENERGY),
    dict(id="well_state", question="Normalised eigenfunctions of the infinite well on [0, a].",
         reference="sqrt(2/a)*sin(n*pi*x/a)",
         symbols=dict(n="integer", x="positive", a="positive"),
         dims=dict(x=L, a=L), answer_dims={"L": -0.5},
         governing="diff(u,x,2)+(n*pi/a)^2*u",
         conventions=[dict(name="overall sign (phase) of an eigenfunction", sign=True)]),
    dict(id="chain_extension", question="Mean extension of a freely jointed chain of N links of length b under force F at thermal energy k (k = k_B T).",
         reference="N*b*(coth(F*b/k)-k/(F*b))",
         symbols=dict(N="positive", b="positive", F="positive", k="positive"),
         dims=dict(b=L, F={"M": 1, "L": 1, "T": -2}, k=ENERGY), answer_dims=L,
         limits=[dict(symbol="F", to="0")]),
    dict(id="dimer_gap", question="Singlet-triplet gap of H = J S1.S2 for two spin-1/2 sites, with S the spin operators.",
         reference="J", symbols=dict(J="positive"), dims=dict(J=ENERGY), answer_dims=ENERGY,
         conventions=[dict(name="Pauli matrices in place of spin operators", replace=dict(J="4*J"))]),
    dict(id="radial_flow", question="Steady radial pressure between p1 at r=a and p2 at r=b.",
         reference="p1+(p2-p1)*log(r/a)/log(b/a)",
         symbols=dict(p1="positive", p2="positive", r="positive", a="positive", b="positive"),
         dims=dict(p1={"P": 1}, p2={"P": 1}, r=L, a=L, b=L), answer_dims={"P": 1},
         governing="diff(r*diff(u,r),r)/r",
         conditions=[dict(at=dict(r="a"), equals="p1"), dict(at=dict(r="b"), equals="p2")]),
    dict(id="broken_reference", question="Deliberately wrong reference: decay rate is missing a factor pi^2.",
         reference="U*sin(pi*x/L)*exp(-D*t/L^2)",
         symbols=dict(U="positive", x="positive", L="positive", D="positive", t="positive"),
         governing="diff(u,t)-D*diff(u,x,2)"),
]
S = lambda *e: [dict(expr=x, by=b) for x, b in e]
responses = [
    dict(item="heat_mode", answer="U*sin(pi*x/L)/exp(D*(pi/L)^2*t)", expect="equivalent",
         steps=S(("U*sin(pi*x/L)*exp(-(pi/L)^2*D*t)", "separation"), ("U*sin(pi*x/L)/exp(D*(pi/L)^2*t)", "algebra"))),
    dict(item="heat_mode", answer="U*sin(pi*x/L)*exp(D*pi^2*t/L^2)", expect="not_equivalent"),
    dict(item="heat_mode", answer="U*sin(pi*x/L)*exp(-D*pi^2*t/L)", expect="dimensionally_inconsistent"),
    dict(item="well_energy", answer="(n*pi*h/a)^2/(2*m)", expect="equivalent",
         steps=S(("(n*pi*h/a)^2/(2*m)", "boundary conditions"))),
    dict(item="well_energy", answer="n^2*pi^2*h^2/(2*m*a^2)", expect="equivalent",
         steps=S(("n^2*pi^2*h^2/(2*m*a^2)", "pattern_guess"))),
    dict(item="well_energy", answer="n^2*pi^2*h^2/(2*m*a^2)", expect="equivalent",
         steps=S(("(n*pi*h/a)^2/(2*m)", "boundary conditions"), ("n^2*pi^2*h^2/(m*a^2)", "algebra"),
                 ("n^2*pi^2*h^2/(2*m*a^2)", "algebra"))),
    dict(item="well_state", answer="-sqrt(2/a)*sin(n*pi*x/a)", expect="equivalent_under_convention",
         steps=S(("-sqrt(2/a)*sin(n*pi*x/a)", "normalisation"))),
    dict(item="well_state", answer="sin(n*pi*x/a)", expect="dimensionally_inconsistent"),
    dict(item="chain_extension", answer="N*b*(1/tanh(F*b/k)-k/(F*b))", expect="equivalent",
         steps=S(("N*b*(cosh(F*b/k)/sinh(F*b/k)-k/(F*b))", "partition function"),
                 ("N*b*(1/tanh(F*b/k)-k/(F*b))", "algebra"))),
    dict(item="chain_extension", answer="N*b^2*F/(3*k)", expect="limit_only"),
    dict(item="dimer_gap", answer="4*J", expect="equivalent_under_convention",
         steps=S(("J+3*J", "eigenvalues"), ("4*J", "algebra"))),
    dict(item="radial_flow", answer="(p1*log(b/r)+p2*log(r/a))/log(b/a)", expect="equivalent",
         steps=S(("(p1*log(b/r)+p2*log(r/a))/log(b/a)", "boundary conditions"))),
    dict(item="broken_reference", answer="U*sin(pi*x/L)*exp(-D*pi^2*t/L^2)", expect="bad_reference"),
]
out = Path(__file__).parent / "data"
out.mkdir(exist_ok=True)
(out / "items.json").write_text(json.dumps(items, indent=2) + "\n")
(out / "responses.jsonl").write_text("".join(json.dumps(r) + "\n" for r in responses))
