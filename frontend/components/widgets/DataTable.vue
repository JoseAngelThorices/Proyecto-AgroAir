<template>
  <el-table v-if="tableData && tableData.length > 0"
            :data="tableData"
            :default-sort="orderBy"
            :border="false"
            height="400px"
            stripe>
    <el-table-column v-for="col of columns"
                     :key="col"
                     :prop="col"
                     :label="col"
                     sortable>
    </el-table-column>
  </el-table>
</template>

<script setup>
import { ElTable, ElTableColumn } from 'element-plus';

// Props
defineProps({
  columns: {
    type: Array,
    required: true
  },
  tableData: {
    type: Array,
    required: true
  },
  orderBy: {
    type: Object,
    default: () => ({})
  }
});
</script>
