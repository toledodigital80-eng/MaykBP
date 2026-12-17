(()=>{var y=`
#define TWO_PI 6.28318530718
#define PI 3.14159265358979323846
`,b=`
vec2 rotate(vec2 uv, float th) {
  return mat2(cos(th), sin(th), -sin(th), cos(th)) * uv;
}
`;var _=`
  float hash21(vec2 p) {
    p = fract(p * vec2(0.3183099, 0.3678794)) + 0.1;
    p += dot(p, p + 19.19);
    return fract(p.x * p.y);
  }
`;var O={maxColorCount:10},w=`#version 300 es
precision mediump float;

uniform float u_time;

uniform vec4 u_colors[${O.maxColorCount}];
uniform float u_colorsCount;

uniform float u_distortion;
uniform float u_swirl;
uniform float u_grainMixer;
uniform float u_grainOverlay;

in vec2 v_objectUV;
out vec4 fragColor;

${y}
${b}
${_}

float valueNoise(vec2 st) {
  vec2 i = floor(st);
  vec2 f = fract(st);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  vec2 u = f * f * (3.0 - 2.0 * f);
  float x1 = mix(a, b, u.x);
  float x2 = mix(c, d, u.x);
  return mix(x1, x2, u.y);
}

float noise(vec2 n, vec2 seedOffset) {
  return valueNoise(n + seedOffset);
}

vec2 getPosition(int i, float t) {
  float a = float(i) * .37;
  float b = .6 + fract(float(i) / 3.) * .9;
  float c = .8 + fract(float(i + 1) / 4.);

  float x = sin(t * b + a);
  float y = cos(t * c + a * 1.5);

  return .5 + .5 * vec2(x, y);
}

void main() {
  vec2 uv = v_objectUV;
  uv += .5;
  vec2 grainUV = uv * 1000.;

  float mixerGrain = 0.;
  if (u_grainMixer > 0.) {
    mixerGrain = .4 * u_grainMixer * (noise(grainUV, vec2(0.)) - .5);
  }

  const float firstFrameOffset = 41.5;
  float t = .5 * (u_time + firstFrameOffset);

  float radius = smoothstep(0., 1., length(uv - .5));
  float center = 1. - radius;
  for (float i = 1.; i <= 2.; i++) {
    uv.x += u_distortion * center / i * sin(t + i * .4 * smoothstep(.0, 1., uv.y)) * cos(.2 * t + i * 2.4 * smoothstep(.0, 1., uv.y));
    uv.y += u_distortion * center / i * cos(t + i * 2. * smoothstep(.0, 1., uv.x));
  }

  vec2 uvRotated = uv;
  uvRotated -= vec2(.5);
  float angle = 3. * u_swirl * radius;
  uvRotated = rotate(uvRotated, -angle);
  uvRotated += vec2(.5);

  vec3 color = vec3(0.);
  float opacity = 0.;
  float totalWeight = 0.;

  for (int i = 0; i < ${O.maxColorCount}; i++) {
    if (i >= int(u_colorsCount)) break;

    vec2 pos = getPosition(i, t) + mixerGrain;
    vec3 colorFraction = u_colors[i].rgb * u_colors[i].a;
    float opacityFraction = u_colors[i].a;

    float dist = length(uvRotated - pos);

    dist = pow(dist, 3.5);
    float weight = 1. / (dist + 1e-3);
    color += colorFraction * weight;
    opacity += opacityFraction * weight;
    totalWeight += weight;
  }

  color /= max(1e-4, totalWeight);
  opacity /= max(1e-4, totalWeight);

  if (u_grainOverlay > 0.) {
    float grainOverlay = valueNoise(rotate(grainUV, 1.) + vec2(3.));
    grainOverlay = mix(grainOverlay, valueNoise(rotate(grainUV, 2.) + vec2(-1.)), .5);
    grainOverlay = pow(grainOverlay, 1.3);

    float grainOverlayV = grainOverlay * 2. - 1.;
    vec3 grainOverlayColor = vec3(step(0., grainOverlayV));
    float grainOverlayStrength = (u_grainOverlay <= 1. ? u_grainOverlay : sqrt(u_grainOverlay)) * abs(grainOverlayV);
    grainOverlayStrength = pow(grainOverlayStrength, .8);
    color = mix(color, grainOverlayColor, min(1., .35 * grainOverlayStrength));

    opacity += .5 * grainOverlayStrength;
  }
  opacity = clamp(opacity, 0., 1.);

  fragColor = vec4(color, opacity);
}
`;function R(t){if(Array.isArray(t))return t.length===4?t:t.length===3?[...t,1]:d;if(typeof t!="string")return d;let r,o,e,c=1;if(t.startsWith("#"))[r,o,e,c]=F(t);else if(t.startsWith("rgb")){let a=C(t);if(a===null)return d;[r,o,e,c]=a}else if(t.startsWith("hsl")){let a=A(t);if(a===null)return d;[r,o,e,c]=I(a)}else return console.error("Unsupported color format",t),d;return[g(r,0,1),g(o,0,1),g(e,0,1),g(c,0,1)]}function F(t){if(t=t.replace(/^#/,""),(t.length===3||t.length===4)&&(t=t.split("").map(a=>a+a).join("")),t.length===6&&(t=t+"ff"),!/^[0-9a-f]{8}$/i.test(t))return console.warn("Invalid hex color"),d;let r=parseInt(t.slice(0,2),16)/255,o=parseInt(t.slice(2,4),16)/255,e=parseInt(t.slice(4,6),16)/255,c=parseInt(t.slice(6,8),16)/255;return[r,o,e,c]}function C(t){let r=t.match(/^rgba?\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([0-9.]+))?\s*\)$/i);return r?[parseInt(r[1]??"0")/255,parseInt(r[2]??"0")/255,parseInt(r[3]??"0")/255,r[4]===void 0?1:parseFloat(r[4])]:null}function A(t){let r=t.match(/^hsla?\s*\(\s*(\d+)\s*,\s*(\d+)%\s*,\s*(\d+)%\s*(?:,\s*([0-9.]+))?\s*\)$/i);return r?[parseInt(r[1]??"0"),parseInt(r[2]??"0"),parseInt(r[3]??"0"),r[4]===void 0?1:parseFloat(r[4])]:null}function I(t){let[r,o,e,c]=t,a=r/360,f=o/100,u=e/100,m,i,p;if(o===0)m=i=p=u;else{let x=(s,h,l)=>(l<0&&(l+=1),l>1&&(l-=1),l<.16666666666666666?s+(h-s)*6*l:l<.5?h:l<.6666666666666666?s+(h-s)*(.6666666666666666-l)*6:s),n=u<.5?u*(1+f):u+f-u*f,v=2*u-n;m=x(v,n,a+1/3),i=x(v,n,a),p=x(v,n,a-1/3)}return[m,i,p,c]}var g=(t,r,o)=>Math.min(Math.max(t,r),o),d=[.5,.5,.5,1];window.MeshFondo=function(t,r,o){let e=t.getContext("webgl2",{preserveDrawingBuffer:!0,premultipliedAlpha:!1,antialias:!1}),c=`#version 300 es
in vec4 a_position; out vec2 v_objectUV;
void main(){ gl_Position = a_position; v_objectUV = a_position.xy * 0.5; }`;function a(n,v){let s=e.createShader(n);if(e.shaderSource(s,v),e.compileShader(s),!e.getShaderParameter(s,e.COMPILE_STATUS))throw new Error(e.getShaderInfoLog(s));return s}let f=e.createProgram();e.attachShader(f,a(e.VERTEX_SHADER,c)),e.attachShader(f,a(e.FRAGMENT_SHADER,w)),e.linkProgram(f),e.useProgram(f);let u=e.createBuffer();e.bindBuffer(e.ARRAY_BUFFER,u),e.bufferData(e.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,-1,1,1,-1,1,1]),e.STATIC_DRAW);let m=e.getAttribLocation(f,"a_position");e.enableVertexAttribArray(m),e.vertexAttribPointer(m,2,e.FLOAT,!1,0,0);let i=n=>e.getUniformLocation(f,n),p=[];r.forEach(n=>p.push(...R(n))),e.uniform4fv(i("u_colors"),new Float32Array(p)),e.uniform1f(i("u_colorsCount"),r.length),e.uniform1f(i("u_distortion"),o.distortion),e.uniform1f(i("u_swirl"),o.swirl),e.uniform1f(i("u_grainMixer"),o.grainMixer||0),e.uniform1f(i("u_grainOverlay"),o.grainOverlay||0);let x=i("u_time");return function(v){e.viewport(0,0,t.width,t.height),e.uniform1f(x,v),e.drawArrays(e.TRIANGLES,0,6)}};})();
