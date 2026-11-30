#include <gtest/gtest.h>
#include <cstdlib>
#include <fstream>
#include <string>
#ifndef ESCX_SOURCE_DIR
#error ESCX_SOURCE_DIR must identify the ESCXML source tree
#endif
TEST(Stage80W3CHarness, DryRunValidatesRegistryAndWritesReports)
{
 const std::string root=ESCX_SOURCE_DIR;
 const std::string json=root+"/conformance/results/stage80-test.json";
 const std::string xml=root+"/conformance/results/stage80-test.xml";
 const std::string command="python3 \""+root+"/conformance/harness/run_w3c.py\" --registry \""+root+"/conformance/W3C_TEST_REGISTRY.csv\" --root \""+root+"\" --dry-run --json \""+json+"\" --junit \""+xml+"\"";
 ASSERT_EQ(0,std::system(command.c_str()));
 std::ifstream j(json.c_str()),x(xml.c_str()); EXPECT_TRUE(j.is_open()); EXPECT_TRUE(x.is_open());
 std::string text((std::istreambuf_iterator<char>(j)),std::istreambuf_iterator<char>()); EXPECT_NE(std::string::npos,text.find("\"skip\": 1"));
}
