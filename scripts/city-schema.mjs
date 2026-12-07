import { readFileSync } from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';

const readSchema = (name) => JSON.parse(readFileSync(new URL(`../schemas/${name}`, import.meta.url), 'utf8'));

const ajv = new Ajv2020({ allErrors: true, strict: true, strictRequired: false });
ajv.addSchema(readSchema('city.schema.json'));
const validateCity = ajv.getSchema('https://joseamaya.github.io/ciudades-sagradas/schemas/city.schema.json');
const validateIndex = ajv.compile(readSchema('city-index.schema.json'));

function pointer(instancePath) {
  if (!instancePath) return '(raíz)';
  return instancePath
    .slice(1)
    .split('/')
    .map((part) => part.replace(/~1/g, '/').replace(/~0/g, '~'))
    .reduce((out, part) => (/^\d+$/.test(part) ? `${out}[${part}]` : out ? `${out}.${part}` : part), '');
}

// Mensajes para reglas del estándar que el texto genérico de Ajv no explica bien.
const RULES = {
  '#/allOf/0/then/required': 'una ciudad con maturity distinto de "research" necesita "version"',
  '#/allOf/1/then/properties/qa/not': 'una ciudad disponible no puede tener qa "not-applicable"',
  '#/allOf/1/then/properties/tour/minItems': 'el estándar pide seis paradas',
  '#/allOf/1/then/properties/tour/maxItems': 'el estándar pide seis paradas',
  '#/allOf/2/then/not': 'una ficha en investigación no debe declarar model, lod ni fallbackModel',
  '#/properties/sources/items/properties/url/pattern': 'debe ser una URL https',
};

function describe(error) {
  const { keyword, params } = error;
  const rule = RULES[error.schemaPath];
  if (rule) return rule;
  switch (keyword) {
    case 'required':
      return `falta el campo "${params.missingProperty}"`;
    case 'additionalProperties':
      return `campo no reconocido "${params.additionalProperty}"`;
    case 'enum':
      return `debe ser uno de: ${params.allowedValues.join(', ')}`;
    case 'const':
      return `debe ser "${params.allowedValue}"`;
    case 'type':
      return `debe ser de tipo ${params.type}`;
    case 'pattern':
      return `formato inválido (patrón ${params.pattern})`;
    case 'minItems':
    case 'maxItems':
      return params.limit === undefined ? error.message : `${keyword === 'minItems' ? 'necesita al menos' : 'admite como máximo'} ${params.limit} elementos`;
    case 'minimum':
    case 'exclusiveMinimum':
    case 'maximum':
    case 'exclusiveMaximum':
      return `debe ser ${{ minimum: '≥', exclusiveMinimum: '>', maximum: '≤', exclusiveMaximum: '<' }[keyword]} ${params.limit}`;
    case 'minLength':
      return 'no puede estar vacío';
    case 'not':
      return 'combinación no permitida para este estado';
    default:
      return error.message;
  }
}

function format(errors, label) {
  const seen = new Set();
  const messages = [];
  for (const error of errors || []) {
    // "if" solo informa que falló la rama "then"; el error útil ya viene aparte.
    if (error.keyword === 'if') continue;
    const message = `${label}: ${pointer(error.instancePath)}: ${describe(error)}`;
    if (!seen.has(message)) {
      seen.add(message);
      messages.push(message);
    }
  }
  return messages;
}

export function checkCitySchema(city, label = city?.id || 'city.json') {
  return validateCity(city) ? [] : format(validateCity.errors, label);
}

export function checkIndexSchema(index, label = 'index.json') {
  return validateIndex(index) ? [] : format(validateIndex.errors, label);
}
