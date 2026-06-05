<script>
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'

  let { storeId, storeName } = $props()

  const colors = STORE_COLORS[storeId] ?? DEFAULT_STORE_COLOR
</script>

<span style="
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  color: {colors.text};
  background: {colors.bg};
  border: 1px solid {colors.border};
  white-space: nowrap;
">
  <span style="width:6px;height:6px;border-radius:50%;background:{colors.border};flex-shrink:0"></span>
  {storeName}
</span>
