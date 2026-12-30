/** The air in a street: far houses fade a little, more near the ground than up at the roofs, and it glows toward the sun. Goes into the `fog` of OpenCities, next to its own haze for the far edge. */
export const air = /* glsl */ `vec3 haze(vec3 c, float d) { return mix(c, uHorizon, smoothstep(uFar * 0.32, uFar * 1.25, d)); }
  vec3 haze(vec3 c, float d, vec3 at) {
    vec3 way = normalize(at - cameraPosition);
    float toSun = pow(max(0.0, dot(way, normalize(uDisc * vec3(1.0, 0.7, 1.0)))), 5.0);
    // The air is thick in the street and thin above it, so a town seen from the sky stays clear.
    float climb = max(0.01, abs(at.y - cameraPosition.y) / 45.0);
    float thick = (1.0 - exp(-d / (uFar * 0.065))) * (1.0 - exp(-climb)) / climb;
    vec3 glow = mix(uHorizon, uHorizon * 0.55 + uGlare * 0.62, toSun);
    c = mix(c, mix(uHorizon * vec3(0.88, 0.95, 1.05), glow, 0.35 + 0.65 * toSun), thick * (0.50 + 0.25 * toSun));
    return haze(c, d);
  }`;
