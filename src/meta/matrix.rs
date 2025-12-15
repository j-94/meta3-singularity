use std::collections::HashMap;

#[derive(Debug, Clone)]
pub enum Atom {
    E,
    A,
    B,
    C,
    D,
}

lazy_static::lazy_static! {
    pub static ref RULES: HashMap<Atom, Vec<Atom>> = {
        HashMap::from([
            (Atom::E, vec![Atom::A, Atom::B]),
            (Atom::A, vec![Atom::E, Atom::C]),
            (Atom::B, vec![Atom::E, Atom::D]),
            (Atom::C, vec![Atom::E]),
            (Atom::D, vec![Atom::E]),
        ])
    };
}

pub fn trace(seed: Atom, depth: usize) -> Vec<Vec<Atom>> {
    let mut result = vec![vec![seed]];
    for i in 1..=depth {
        let prev = &result[i - 1];
        let mut next = vec![];
        for atom in prev {
            if let Some(children) = RULES.get(atom) {
                next.extend(children.clone());
            }
        }
        result.push(next);
    }
    result
}