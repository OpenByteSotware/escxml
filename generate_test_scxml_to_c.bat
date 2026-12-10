REM python converter\escxmlc.py <filename> --backend c --output generated --name <testname>
python converter\escxmlc.py converter/tests/fixtures/benchmark_256_states.scxml --backend c --output generated --name benchmark_256

python converter\escxmlc.py C:\projects\SourceCode\git_repos\open_source\escxml\converter\tests\fixtures\stage88_late_binding.scxml --backend c --output generated --name late_binding
python converter\escxmlc.py C:\projects\SourceCode\git_repos\open_source\escxml\converter\tests\fixtures\stage87_datamodel_in.scxml --backend c --output generated --name datamodel_in
python converter\escxmlc.py converter\tests\fixtures\structural.scxml --backend c --output generated --name structural
python converter\escxmlc.py C:\projects\SourceCode\git_repos\open_source\escxml\converter\tests\fixtures\stage89_initial_transition_content.scxml --backend c --output generated --name initial_transition
python converter\escxmlc.py converter\tests\fixtures\stage91_eventless_fallback.scxml --backend c --output generated --name eventless_fallback
python converter\escxmlc.py converter\tests\fixtures\stage91_guard_fallback.scxml --backend c --output generated --name guard_fallback
python converter\escxmlc.py converter\tests\fixtures\stage94_semantic_validation.scxml --backend c --output generated --name stage94_semantic_validation
python converter\escxmlc.py converter\tests\fixtures\stage95_limits.scxml --backend c --output generated --name stage95_limits
python converter\escxmlc.py converter\tests\fixtures\stage96_ecmascript.scxml --backend c --output generated --name ecmascript96
python converter\escxmlc.py converter\tests\fixtures\stage97_ecmascript.scxml --backend c --output generated --name ecmascript97
python converter\escxmlc.py converter\tests\fixtures\stage98_typed_numeric.scxml --backend c --output generated --name ecmascript98
python converter\escxmlc.py converter\tests\fixtures\stage99_number.scxml --backend c --output generated --name stage99_number
python converter\escxmlc.py converter\tests\fixtures\stage100_typed_comparisons.scxml --backend c --output generated --name stage100_typed_comparisons
python converter\escxmlc.py converter\tests\fixtures\stage101_tagged_values.scxml --backend c --output generated --name stage101_tagged_values
python converter\escxmlc.py converter\tests\fixtures\stage102_null_undefined_truthiness.scxml --backend c --output generated --name stage102_null_undefined_truthiness
python converter\escxmlc.py converter\tests\fixtures\stage103_strings.scxml --backend c --output generated --name stage103_strings
python converter\escxmlc.py converter\tests\fixtures\stage104_utf16.scxml --backend c --output generated --name stage104_utf16
python converter\escxmlc.py converter\tests\fixtures\stage105_string_index_length.scxml --backend c --output generated --name stage105_string_index_length
python converter\escxmlc.py converter\tests\fixtures\stage106_string_methods.scxml --backend c --output generated --name stage106_string_methods
python converter\escxmlc.py converter\tests\fixtures\stage107_string_ranges.scxml --backend c --output generated --name stage107_string_ranges
python converter\escxmlc.py converter\tests\fixtures\stage108_string_search.scxml --backend c --output generated --name stage108_string_search
python converter\escxmlc.py converter\tests\fixtures\stage109_replace.scxml --backend c --output generated --name stage109_replace
python converter\escxmlc.py converter\tests\fixtures\stage110_regex_replace.scxml --backend c --output generated --name stage110_regex_replace
python converter\escxmlc.py converter\tests\fixtures\stage111_w3c_test310.scxml --backend c --output generated --name stage111_w3c_test310
python converter\escxmlc.py converter/tests/fixtures/stage112_w3c_condition_error.scxml --backend c --output generated --name stage112_w3c_condition_error
python converter\escxmlc.py converter/tests/fixtures/stage113_w3c_raise_order.scxml --backend c --output generated --name stage113_w3c_raise_order
python converter\escxmlc.py converter/tests/fixtures/stage114_w3c_executable_error.scxml --backend c --output generated --name stage114_w3c_executable_error
python converter\escxmlc.py converter/tests/fixtures/stage116_w3c_done_state.scxml --backend c --output generated --name stage116_w3c_done_state
python converter\escxmlc.py converter/tests/fixtures/stage117_w3c_parallel_done.scxml --backend c --output generated --name stage117_w3c_parallel_done
python converter\escxmlc.py converter/tests/fixtures/stage118_w3c_donedata.scxml --backend c --output generated --name stage118_w3c_donedata

python converter\escxmlc.py converter/tests/fixtures/stage119_w3c_event_scope.scxml --backend c --output generated --name stage119_w3c_event_scope

python converter\escxmlc.py converter\tests\fixtures\stage121_w3c_system_variables.scxml --backend c --output generated --name stage121_w3c_system_variables

python converter\escxmlc.py converter/tests/fixtures/stage120_w3c_system_context.scxml --backend c --output generated --name stage120_w3c_system_context

python converter\escxmlc.py converter\tests\fixtures\stage122_w3c_event_metadata.scxml --backend c --output generated --name stage122_w3c_event_metadata

python converter\escxmlc.py converter\tests\fixtures\stage123_w3c_early_binding.scxml --backend c --output generated --name stage123_w3c_early_binding

python converter\escxmlc.py converter\tests\fixtures\stage123_w3c_late_binding.scxml --backend c --output generated --name stage123_w3c_late_binding

python converter\escxmlc.py converter\tests\fixtures\stage124_w3c_transition_domains.scxml --backend c --output generated --name stage124_w3c_transition_domains

python converter\escxmlc.py converter\tests\fixtures\stage125_w3c_history.scxml --backend c --output generated --name stage125_w3c_history

python converter\escxmlc.py converter\tests\fixtures\stage126_w3c_eventless_first.scxml --backend c --output generated --name stage126_w3c_eventless_first

python converter\escxmlc.py converter\tests\fixtures\stage126_w3c_microstep_order.scxml --backend c --output generated --name stage126_w3c_microstep_order

python converter\escxmlc.py converter\tests\fixtures\stage126_w3c_optimal_set.scxml --backend c --output generated --name stage126_w3c_optimal_set

python converter\escxmlc.py converter\tests\fixtures\stage127_w3c_error_queue.scxml --backend c --output generated --name stage127_w3c_error_queue

python converter\escxmlc.py converter\tests\fixtures\stage127_w3c_invoke_external_order.scxml --backend c --output generated --name stage127_w3c_invoke_external_order

python converter\escxmlc.py converter\tests\fixtures\stage128_parent.scxml --backend c --output generated --name stage128_parent

python converter\escxmlc.py converter\tests\fixtures\stage129_parent.scxml --backend c --output generated --name stage129_parent

python converter\escxmlc.py conformance\w3c\official\ecmascript\test355.scxml --backend c --output generated --name w3c_test355

python converter\escxmlc.py conformance\w3c\official\ecmascript\test364.scxml --backend c --output generated --name w3c_test364

python converter\escxmlc.py conformance\w3c\official\ecmascript\test576.scxml --backend c --output generated --name w3c_test376

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test355.scxml --backend c --output generated --name w3c_adapt_test355
 
python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test364.scxml --backend c --output generated --name w3c_adapt_test364

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test576.scxml --backend c --output generated --name w3c_adapt_test576


python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test375.scxml --backend c --output generated --name w3c_adapt_test375

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test376.scxml --backend c --output generated --name w3c_adapt_test376

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test377.scxml --backend c --output generated --name w3c_adapt_test377

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test378.scxml --backend c --output generated --name w3c_adapt_test378

python converter\escxmlc.py conformance\w3c\official\ecmascript\test375.scxml --backend c --output generated --name w3c_test375

python converter\escxmlc.py conformance\w3c\official\ecmascript\test376.scxml --backend c --output generated --name w3c_test376

python converter\escxmlc.py conformance\w3c\official\ecmascript\test377.scxml --backend c --output generated --name w3c_test377

python converter\escxmlc.py conformance\w3c\official\ecmascript\test378.scxml --backend c --output generated --name w3c_test378



python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test372.scxml --backend c --output generated --name w3c_adapt_test372

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test570.scxml --backend c --output generated --name w3c_adapt_test570

python converter\escxmlc.py conformance\w3c\official\ecmascript\test372.scxml --backend c --output generated --name w3c_test372

python converter\escxmlc.py conformance\w3c\official\ecmascript\test570.scxml --backend c --output generated --name w3c_test570

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test415.scxml --backend c --output generated --name w3c_adapt_test415

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test416.scxml --backend c --output generated --name w3c_adapt_test416

python converter\escxmlc.py conformance\w3c\official\ecmascript\test415.scxml --backend c --output generated --name w3c_test415

python converter\escxmlc.py conformance\w3c\official\ecmascript\test416.scxml --backend c --output generated --name w3c_test416

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test396.scxml --backend c --output generated --name w3c_adapt_test396

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test399.scxml --backend c --output generated --name w3c_adapt_test399


python converter\escxmlc.py conformance\w3c\official\ecmascript\test396.scxml --backend c --output generated --name w3c_test396

python converter\escxmlc.py conformance\w3c\official\ecmascript\test399.scxml --backend c --output generated --name w3c_test399

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test503.scxml --backend c --output generated --name w3c_adapt_test503

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test412.scxml --backend c --output generated --name w3c_adapt_test412


python converter\escxmlc.py conformance\w3c\official\ecmascript\test503.scxml --backend c --output generated --name w3c_test503

python converter\escxmlc.py conformance\w3c\official\ecmascript\test412.scxml --backend c --output generated --name w3c_test412

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test387.scxml --backend c --output generated --name w3c_adapt_test387 

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test388.scxml --backend c --output generated --name  w3c_adapt_test388

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test579.scxml --backend c --output generated --name w3c_adapt_test579

python converter\escxmlc.py conformance\w3c\adapted\ecmascript\test580.scxml --backend c --output generated --name w3c_adapt_test580


python converter\escxmlc.py conformance\w3c\official\ecmascript\test387.scxml --backend c --output generated --name w3c_test387

python converter\escxmlc.py conformance\w3c\official\ecmascript\test388.scxml --backend c --output generated --name w3c_test388

python converter\escxmlc.py conformance\w3c\official\ecmascript\test579.scxml --backend c --output generated --name w3c_test579

python converter\escxmlc.py conformance\w3c\official\ecmascript\test580.scxml --backend c --output generated --name w3c_test580

python converter\escxmlc.py conformance\w3c\official\ecmascript\test403.scxml --backend c --output generated --name w3c_test403 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test404.scxml --backend c --output generated --name w3c_test404 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test405.scxml --backend c --output generated --name w3c_test405 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test406.scxml --backend c --output generated --name w3c_test406 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test411.scxml --backend c --output generated --name w3c_test411 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test419.scxml --backend c --output generated --name w3c_test419 --explicit-final pass


python converter\escxmlc.py conformance\w3c\official\ecmascript\test504.scxml --backend c --output generated --name w3c_test504 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test505.scxml --backend c --output generated --name w3c_test505 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test506.scxml --backend c --output generated --name w3c_test506 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test533.scxml --backend c --output generated --name w3c_test533 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test407.scxml --backend c --output generated --name w3c_test407 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test409.scxml --backend c --output generated --name w3c_test409 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test413.scxml --backend c --output generated --name w3c_test413 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test417.scxml --backend c --output generated --name w3c_test417 --explicit-final pass


python converter\escxmlc.py conformance\w3c\official\ecmascript\test144.scxml --backend c --output generated --name w3c_test144 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test310.scxml --backend c --output generated --name w3c_test310 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test318.scxml --backend c --output generated --name w3c_test318 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\test319.scxml --backend c --output generated --name w3c_test319 --explicit-final pass


python converter\escxmlc.py conformance\w3c\official\ecmascript\test421.scxml --backend c --output generated --name w3c_test421 --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage144_external.scxml --backend c --output generated --name w3c_test144_external --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\01_number.scxml --backend c --output generated --name number_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\02_boolean.scxml --backend c --output generated --name boolean_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\03_string.scxml --backend c --output generated --name string_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\04_mixed.scxml --backend c --output generated --name mixed_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\05_nested.scxml --backend c --output generated --name nested_test --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\06_context.scxml --backend c --output generated --name context_test --explicit-final pass


python converter\escxmlc.py conformance\w3c\official\ecmascript\check401_402_error_event.scxml --backend c --output generated --name w3c_test402 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check330_event_fields.scxml --backend c --output generated --name w3c_test330 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check325_ioprocessors.scxml --backend c --output generated --name w3c_test325 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check321_323_system.scxml --backend c --output generated --name w3c_test321 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check294_donedata.scxml --backend c --output generated --name w3c_test294 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check280_late.scxml --backend c --output generated --name w3c_test280 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check279_early.scxml --backend c --output generated --name w3c_test279 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\check158_order.scxml --backend c --output generated --name w3c_test158 --explicit-final pass


python converter\escxmlc.py conformance\w3c\official\ecmascript\b159_abandon_invalid_delay.scxml --backend c --output generated --name w3c_test159 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b159_no_following_raise.scxml --backend c --output generated --name w3c_test159no --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b309_bad_condition.scxml --backend c --output generated --name w3c_test309 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b344_error_condition.scxml --backend c --output generated --name w3c_test344 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b401_platform_error.scxml --backend c --output generated --name w3c_test401 --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\b402_recovery.scxml --backend c --output generated --name w3c_test402_rec --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\c422_parent.scxml --backend c --output generated --name w3c_test422_parent --explicit-final pass

python converter\escxmlc.py conformance\w3c\official\ecmascript\c423_parent.scxml --backend c --output generated --name w3c_test423_parent --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage148_test423_parent.scxml --backend c --output generated --name w3c_fix_test_adapt_423_parent --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage149_test422_parent.scxml --backend c --output generated --name w3c_fix_test422 --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage_ecma_numeric_math_time.scxml --backend c --output generated --name ecma_math_time --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\numeric_round_edges.scxml --backend c --output generated --name numeric_round_edges --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage_numeric_sign_pass_fail.scxml --backend c --output generated --name numeric_sign_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage_numeric_cbrt_pass_fail.scxml --backend c --output generated --name numeric_cbrt_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\math_constants_pass_fail.scxml --backend c --output generated --name math_constants_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage3_math_functions_pass_fail.scxml --backend c --output generated --name math_function_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage4_numeric_extensions.scxml --backend c --output generated --name numeric_extensions_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage5_hyperbolic_pass_fail.scxml --backend c --output generated --name math_hyperbolic_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage6_inverse_hyperbolic_pass_fail.scxml --backend c --output generated --name math_inverse_hyper_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\math_loge_pass_fail.scxml --backend c --output generated --name math_loge_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\remainder_special_value_test.scxml --backend c --output generated --name remainder_special_value_test_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\remainder_arithmetic_test.scxml --backend c --output generated --name remainder_arth_test_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage9_pow_pass_fail.scxml --backend c --output generated --name math_pow_pass_fail --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage10_numeric_semantics_pass_fail.scxml --backend c --output generated --name numeric_semantics_pass --explicit-final pass


python converter\escxmlc.py converter\tests\fixtures\stage11_array_pass_fail.scxml --backend c --output generated --name array_length_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage12_array_write_pass_fail.scxml --backend c --output generated --name array_write_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage13_foreach_pass_fail.scxml --backend c --output generated --name foreach_construct_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_16_nested.scxml --backend c --output generated --name test_foreach_nested_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_15_reverse_weight.scxml --backend c --output generated --name test_foreach_reverse_weight_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_14_large.scxml --backend c --output generated --name test_foreach_large_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_13_decimal.scxml --backend c --output generated --name test_foreach_decimal_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_12_zero_values.scxml --backend c --output generated --name test_foreach_values_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_11_index_binding.scxml --backend c --output generated --name test_foreach_index_binding_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_10_mutation.scxml --backend c --output generated --name test_foreach_mutation_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_09_conditional.scxml --backend c --output generated --name test_foreach_conditional_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_08_no_index.scxml --backend c --output generated --name test_foreach_no_index_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_07_item_final.scxml --backend c --output generated --name test_foreach_item_final_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_06_order.scxml --backend c --output generated --name test_foreach_order_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_05_negative.scxml --backend c --output generated --name test_foreach_negative_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_04_single.scxml --backend c --output generated --name test_foreach_single_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_03_empty.scxml --backend c --output generated --name test_foreach_empty_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_02_index.scxml --backend c --output generated --name test_foreach_index_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\foreach\test_01_sum.scxml --backend c --output generated --name test_foreach_sum_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage15_array_methods_pass_fail.scxml --backend c --output generated --name array_methods_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage16_array_indexof_pass_fail.scxml --backend c --output generated --name array_indexof_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage17_array_lastindexof_pass_fail.scxml --backend c --output generated --name array_lastindexof_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage18_array_includes_pass_fail.scxml --backend c --output generated --name array_includes_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage19_array_search_semantics_pass_fail.scxml --backend c --output generated --name array_search_semantics_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage20_array_slice_pass_fail.scxml --backend c --output generated --name array_slice_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage21_array_concat_reverse_pass_fail.scxml --backend c --output generated --name array_concat_reverse_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage22_array_operations_pass_fail.scxml --backend c --output generated --name array_operations_pass --explicit-final pass

python converter\escxmlc.py converter\tests\fixtures\stage22_splice_insert_pass_fail.scxml --backend c --output generated --name array_splice_insert_pass --explicit-final pass








REM python converter\escxmlc.py --backend c --output generated --name --explicit-final pass
