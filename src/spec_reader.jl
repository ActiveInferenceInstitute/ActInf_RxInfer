# Reading the committed Generalized Notation Notation document.
#
# This file is dependency free on purpose. `src/ActInf_RxInfer.jl` includes it
# so the implementation is built from the declarations in
# `specs/coin_flip.gnn.md`, and `scripts/validate_gnn_spec.py` runs it with a
# bare `julia` binary to compare the declared parameters across the pinned GNN
# parser, the Python reader, and this reader. Do not add `using` statements.

"""
    GNNSpecParameters

Parameters of the Beta-Bernoulli coin-flip model declared by
`specs/coin_flip.gnn.md`.
"""
struct GNNSpecParameters
    prior_a::Float64
    prior_b::Float64
    theta_true::Float64
    n_observations::Int
    seed::Int
end

"""Absolute path of the committed GNN document."""
const SPEC_PATH = joinpath(dirname(@__DIR__), "specs", "coin_flip.gnn.md")

"""Absolute path of the discrete-POMDP GNN document."""
const STATIC_PERCEPTION_SPEC_PATH = joinpath(dirname(@__DIR__), "specs", "static_perception.gnn.md")

# Quote a caller-supplied name so it matches literally inside a regex (PCRE \Q...\E).
function _regex_literal(name::AbstractString)::String
    occursin("\\E", name) && throw(ArgumentError("name must not contain \\E: $(repr(name))"))
    return "\\Q" * name * "\\E"
end

"""
    spec_section(path, name) -> String

Return the body of the `## name` section of the GNN document at `path`.
"""
function spec_section(path::AbstractString, name::AbstractString)::String
    text = read(path, String)
    header = match(Regex("(?m)^##[ \\t]*" * _regex_literal(name) * "[ \\t]*\$"), text)
    header === nothing && throw(ArgumentError("section '## $name' not found in $path"))
    tail = header.offset + ncodeunits(header.match)
    tail > ncodeunits(text) && return ""
    body = SubString(text, nextind(text, tail))
    following = findfirst(Regex("(?m)^##[ \\t]+[^ \\t]"), body)
    following === nothing && return String(body)
    first(following) == 1 && return ""
    return String(SubString(body, 1, first(following) - 1))
end

function _spec_scalar_literal(path::AbstractString, key::AbstractString)
    section = spec_section(path, "InitialParameterization")
    pattern = Regex("(?m)^[ \\t]*" * _regex_literal(key) * "[ \\t]*=[ \\t]*\\{[ \\t]*\\(([^)]*)\\)[ \\t]*\\}")
    found = match(pattern, section)
    found === nothing && throw(
        ArgumentError("scalar '$key' is not declared in InitialParameterization of $path")
    )
    return strip(found.captures[1])
end

"""
    spec_scalar(path, key) -> Float64

Return the finite number declared for `key` in the `InitialParameterization` section.
"""
function spec_scalar(path::AbstractString, key::AbstractString)::Float64
    literal = _spec_scalar_literal(path, key)
    value = tryparse(Float64, literal)
    (value === nothing || !isfinite(value)) && throw(
        ArgumentError("declared value for '$key' in $path is not a finite number: $literal")
    )
    return value
end

function _spec_integer(path::AbstractString, key::AbstractString)::Int
    literal = _spec_scalar_literal(path, key)
    # Retain the digits in decimal and exponent forms before testing integrality.
    # Rounding away from zero also keeps a tiny nonzero literal from becoming zero.
    value = try
        BigFloat(literal, RoundFromZero; precision = 4 * ncodeunits(literal) + 64)
    catch error
        error isa ArgumentError || rethrow()
        nothing
    end
    if value === nothing || !isfinite(value) || !isinteger(value) ||
            !(typemin(Int) <= value <= typemax(Int))
        throw(ArgumentError("declared value for '$key' in $path is not an exact Int: $literal"))
    end
    return Int(value)
end

"""
    spec_dimensions(path, key) -> Vector{Int}

Return the dimensions declared for `key` in the `StateSpaceBlock` section,
e.g. `[2, 2]` for `A[2,2,type=float]`.
"""
function spec_dimensions(path::AbstractString, key::AbstractString)::Vector{Int}
    section = spec_section(path, "StateSpaceBlock")
    found = match(Regex("(?m)^[ \t]*" * _regex_literal(key) * "\\[([^\\]]*)\\]"), section)
    found === nothing && throw(
        ArgumentError("variable '$key' is not declared in StateSpaceBlock of $path")
    )
    dims = [
        parse(Int, strip(part)) for part in split(first(found.captures), ',') if
        occursin(r"^\s*\d+\s*$", part)
    ]
    isempty(dims) && throw(ArgumentError("variable '$key' in $path declares no dimensions"))
    return dims
end

# Return the text inside the outermost braces of a named InitialParameterization
# declaration, so a nested matrix declaration is not truncated at its first `)`.
function _spec_declaration_body(path::AbstractString, key::AbstractString)
    section = spec_section(path, "InitialParameterization")
    opener = match(Regex("(?m)^[ \t]*" * _regex_literal(key) * "[ \t]*=[ \t]*\\{"), section)
    opener === nothing && throw(
        ArgumentError("declaration '$key' is not found in InitialParameterization of $path")
    )
    start = nextind(section, opener.offset + ncodeunits(opener.match) - 1)
    depth = 1
    stop = 0
    index = start
    while index <= lastindex(section)
        character = section[index]
        if character == '{'
            depth += 1
        elseif character == '}'
            depth -= 1
            if depth == 0
                stop = index
                break
            end
        end
        index = nextind(section, index)
    end
    depth == 0 || throw(ArgumentError("declaration '$key' in $path has unbalanced braces"))
    start <= stop || throw(ArgumentError("declaration '$key' in $path is empty"))
    return SubString(section, start, prevind(section, stop))
end

const _DECLARED_NUMBER = Regex("-?(?:\\d+(?:\\.\\d*)?|\\.\\d+)(?:[eE][-+]?\\d+)?")

"""
    spec_matrix(path, key) -> Array{Float64}

Return the numeric declaration of `key` with the shape from `spec_dimensions`.

The values are read in declaration order with the first declared dimension
varying slowest (`A[(0.9, 0.2), (0.1, 0.8)]` is the 2×2 matrix
`[0.9 0.2; 0.1 0.8]`).
"""
function spec_matrix(path::AbstractString, key::AbstractString)::Array{Float64}
    dims = spec_dimensions(path, key)
    body = _spec_declaration_body(path, key)
    values = [parse(Float64, found.match) for found in eachmatch(_DECLARED_NUMBER, body)]
    expected = prod(dims)
    length(values) == expected || throw(
        ArgumentError(
            "declaration '$key' in $path has $(length(values)) numbers; " *
            "its StateSpaceBlock dimensions $dims require $expected"
        )
    )
    length(dims) == 1 && return values
    array = reshape(values, reverse(dims)...)
    return permutedims(array, ndims(array):-1:1)
end

"""
    spec_model_name(path = SPEC_PATH) -> String

Return the model name declared by the GNN document.
"""
function spec_model_name(path::AbstractString = SPEC_PATH)::String
    return strip(spec_section(path, "ModelName"))
end

"""
    spec_parameters(path = SPEC_PATH) -> GNNSpecParameters

Read the coin-flip model parameters declared by the GNN document.
"""
function spec_parameters(path::AbstractString = SPEC_PATH)::GNNSpecParameters
    return GNNSpecParameters(
        spec_scalar(path, "a"),
        spec_scalar(path, "b"),
        spec_scalar(path, "theta_true"),
        _spec_integer(path, "n_observations"),
        _spec_integer(path, "seed"),
    )
end

"""
    spec_summary(path = SPEC_PATH) -> String

Return `key=value` lines describing the declared model, the form consumed by
`scripts/validate_gnn_spec.py`.
"""
function spec_summary(path::AbstractString = SPEC_PATH)::String
    parameters = spec_parameters(path)
    return join(
        (
            "model_name=" * spec_model_name(path),
            "prior_a=$(parameters.prior_a)",
            "prior_b=$(parameters.prior_b)",
            "theta_true=$(parameters.theta_true)",
            "n_observations=$(parameters.n_observations)",
            "seed=$(parameters.seed)",
        ),
        "\n",
    )
end
