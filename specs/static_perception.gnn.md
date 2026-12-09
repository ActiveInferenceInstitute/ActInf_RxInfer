# GNN Specification: ActInf_RxInfer Static Perception Model

## GNNSection

ActInfPOMDP

## GNNVersionAndFlags

GNN v1.1

## ModelName

ActInf_RxInfer Static Perception Model

## ModelAnnotation

The minimal discrete POMDP: two hidden states observed through a 2x2
likelihood matrix `A` with a uniform prior `D`, plus a two-action transition
tensor `B` so the document is a complete POMDP that GNN's RxInfer.jl renderer
can consume. Perception is a single Bayesian update of `D` by the likelihood
row `A[o, :]` selected by the observation; the transition and preference
components are declared for renderer compatibility and do not affect that
update.

Adapted from GNN `574a43ed25670d52e1e6c0a8418ab25cb2f47041:input/gnn_files/basics/static_perception.md`
(MIT licence, Generalized Notation Notation project,
https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation).
The matrices are unchanged from that exemplar; this document adds the
ActInf_RxInfer naming, the analytic posterior it is tested against, and the
`ModelParameters` the pinned renderer requires.

`examples/generated/static_perception.jl` is the committed render of this
document. For an observation `o` and uniform `D`, the posterior is

q(s) = D[s] A[o,s] / sum_j D[j] A[o,j],

so `o=0` gives `(0.45, 0.10) / 0.55 ≈ (0.818182, 0.181818)` and `o=1` gives
`(0.05, 0.40) / 0.45 ≈ (0.111111, 0.888889)`.

## StateSpaceBlock

# Generative model parameters

A[2,2,type=float]     # Likelihood matrix: P(observation | hidden state)
B[2,2,2,type=float]   # Transition matrix: B[next_state, previous_state, action]
C[2,type=float]       # Preference vector over observations (neutral)
D[2,1,type=float]     # Prior belief over hidden states

# Hidden state

s[2,1,type=float]     # Hidden state (posterior belief)

# Observation

o[2,1,type=int]       # Observation (one-hot encoded)

# Action

u[1,type=int]         # Action taken

## Connections

D>s
s-A
A-o
C-o
s-B
B>u
u>s

## InitialParameterization

# Asymmetric sensor: P(o=0|s=0)=0.9; P(o=1|s=1)=0.8

A={
  (0.9, 0.2),
  (0.1, 0.8)
}

# Minimal transitions: action 0 = stay, action 1 = flip state. The transition
# tensor B is stored as (next_state, previous_state, action); per-action slices
# are column-stochastic: rows are next states, columns are previous states, and
# each column sums to 1 over next states.

B={
  ( (0.95, 0.05), (0.05, 0.95) ),
  ( (0.05, 0.95), (0.95, 0.05) )
}

# Neutral preference over observations

C={(0.0, 0.0)}

# Uniform prior over hidden states

D={(0.5, 0.5)}

## Equations

A[o,s] = P(o | s). For the single observation o, Bayesian perception is
q(s) = D[s] A[o,s] / sum_j D[j] A[o,j]. Equivalently, for one-hot o,
q = softmax(log D + log(A^T o)). A is a likelihood, not a posterior Q(s|o).

The optional transition component uses B[next,previous,action]. Action 0
stays with probability 0.95; action 1 flips with probability 0.95.
For a chosen action u, the predicted next-state belief is
q_next = B[:,:,u] q.

The neutral preference vector `C` does not make active planning necessary for
this static perception baseline.

## Time

Static

## ActInfOntologyAnnotation

A=LikelihoodMatrix
B=TransitionMatrix
C=PreferenceVector
D=Prior
s=HiddenState
o=Observation
u=Action

## ModelParameters

b_tensor_order: next_state_previous_state_action

num_hidden_states: 2
num_obs: 2
num_actions: 2
num_timesteps: 5
random_seed: 42
inference_iterations: 20
action_precision: 4.0
inference_mode: batch

## Footer

ActInf_RxInfer static perception model — discrete POMDP fixture adapted from
the GNN `static_perception.md` exemplar (MIT licence, GNN project). Authored
by hand as the single source of truth for the model. Validated and rendered
with the pinned upstream parser and renderer recorded in `specs/gnn-pin.json`.

## Signature

Not cryptographically signed.
