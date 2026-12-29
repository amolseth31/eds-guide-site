const STOP = new Set(('a an the and or of to in on for with is are was be do does how what why when where which who can '
  + 'i my me we you your it this that these those from by at as if not no any about into use using get make need want '
  + 'should would could there their its please tell show give add create new another second guide set up '
  + 'build building creating configure configuring configuration install implement enable step steps setup').split(' '));

const stem = (w) => (w.length > 4 ? w.replace(/(ing|ed|es|s)$/, '') : w);

/**
 * Splits text into search words. Latin words are lower-cased and lightly stemmed.
 * Chinese text is split into single characters and pairs.
 * @param {string} text text to split
 * @returns {string[]} words
 */
export default function tokens(text) {
  const out = [];
  const words = (text || '').toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .match(/[\p{L}\p{N}]+/gu) || [];
  words.forEach((w) => {
    if (/\p{Script=Han}/u.test(w)) {
      const chars = [...w];
      out.push(...chars);
      for (let i = 0; i < chars.length - 1; i += 1) out.push(chars[i] + chars[i + 1]);
    } else if (w.length > 1 && !STOP.has(w)) {
      out.push(stem(w));
    }
  });
  return out;
}
