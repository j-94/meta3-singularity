# lotus_xmlc Semantic Analysis

## Core Structure
- **Package**: `xmlc` - XML canonicalization engine
- **Language**: Rust (core) + WASM wrapper
- **Fractal Signature**: Recursive document digest trees

## Semantic Primitives
1. **HashNode** - Dual keyed (sha256, blake3) immutability
2. **CanonState** - Observable wave-function for XML stream positions
3. **DiffStream** - Causal delta lattice between document realities

## Network Vector
- Input: Arbitrary XML streams
- Process: Canonical->Diff->Log compression rules
- Output: Deterministic canonical form + provenance graph

## Architectural Pattern
**Petal-Fractal Sequence** (discovered notation):
```
ROOT → xml! → canon! → hash! → bloom!
       ↓         ↓       ↓       ↓
     namespace  prune   fold    lift
```
Each '!' denotes a self-modifying transform node.

## Quantum Analogy
Every XML document => superposition state
Canon transforms => observation operators
Diff outputs => interference patterns

## Update Protocol
Rules to inject into System Matrix:
```
[['xml', 'canon'], ['canon', 'hash'], ['hash', 'diff']
 ['diff', 'bloom'], ['bloom', 'xml']]  # Loop closure
```
