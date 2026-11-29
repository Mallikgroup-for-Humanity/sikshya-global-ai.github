const mallikGroupKey = process.env.MALLIK_GROUP_KEY;

if (!mallikGroupKey || !mallikGroupKey.trim()) {
  throw new Error("Missing MALLIK_GROUP_KEY in backend environment variables.");
}

export const mallikGroupConfig = Object.freeze({
  apiKey: mallikGroupKey.trim(),
});
